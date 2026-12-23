"""Index/tree privacy checks and reversible pre-commit installation."""
from __future__ import annotations

import argparse
import hashlib
import importlib.machinery
import importlib.util
import json
import os
from pathlib import Path, PurePosixPath
import re
import shutil
import subprocess
import sys
import threading
import time
import fnmatch

HERE = Path(__file__).resolve().parent
BACKUP = "pre-commit.privacy-gate-previous"
BUNDLE = "privacy-gate.d"
BUNDLE_FILES = ("executable_privacy-gate", "privacy_gate.py", "executable_audit-public-history", "privacy_gate_approvals.json")
# Keep executable scanner entry point and history CLI on the same implementation.
scanner_path = HERE / "executable_audit-public-history"
if not scanner_path.is_file():
    scanner_path = HERE / "audit-public-history"
loader = importlib.machinery.SourceFileLoader("public_history_scanner", str(scanner_path))
spec = importlib.util.spec_from_loader(loader.name, loader)
scanner = importlib.util.module_from_spec(spec)
loader.exec_module(scanner)


class GateError(RuntimeError):
    pass


class SafeParser(argparse.ArgumentParser):
    def error(self, message):
        prefix = "" if "--plain" in sys.argv else "🔒 "
        print(prefix + "Privacy gate ERROR: invalid arguments; use --help locally.", file=sys.stderr)
        raise SystemExit(2)


def git(repo: Path, *args: str, optional: bool = False) -> bytes:
    result = subprocess.run(["git", "--no-replace-objects", "--no-optional-locks", *args], cwd=repo, capture_output=True)
    if result.returncode and not (optional and result.returncode == 1):
        raise GateError("Git candidate inspection failed")
    return result.stdout


def reference(value: bytes) -> str:
    return hashlib.sha256(value).hexdigest()[:12]


def private_path(path: str) -> bool:
    parts = PurePosixPath(path).parts
    lower = [part.lower() for part in parts]
    name = lower[-1]
    if path == "second-brain/README.md":
        return False
    return (
        any(part in {"recovery", "recoveries", "backup", "backups", "private", ".aws", "dot_ssh", ".ssh", "private_dot_gnupg", "dot_minikube"} for part in lower)
        or path.startswith(("benchmarks/metaprompt/runs/", "benchmarks/metaprompt-selection/runs/", "second-brain/", "dot_kube/private_config"))
        or name in {"auth.json", "credentials.json", "cookies.txt", "cookies.sqlite", "session.json", "session.jsonl", ".chezmoi.toml", ".chezmoidata.toml", ".chezmoidata.yaml"}
        or (name == ".env" or name.startswith(".env.")) and name != ".env.example"
        or name.endswith((".key", ".pem", ".p12", ".pfx", ".local"))
        or ".local." in name
    )


def rules_for(repo: Path, explicit: Path | None):
    configured = git(repo, "config", "--path", "--get", "privacyGate.rules", optional=True).rstrip(b"\n")
    path = explicit or (Path(os.fsdecode(configured)) if configured else None)
    if path is not None:
        path = path.expanduser()
        if not path.is_absolute():
            path = repo / path
        # Local private policy must never be a public candidate itself.
        resolved = path.resolve()
        if resolved.is_relative_to(repo.resolve()):
            raise GateError("Private rules must live outside the repository")
    try:
        rules = scanner.expand_literal_sources(scanner.load_rules(path), repo)
    except scanner.AuditError as error:
        raise GateError(str(error)) from error
    identities = []
    source = b""
    if path:
        source = path.read_bytes()
        payload = json.loads(source.decode("utf-8"))
        identities = payload.get("approved_public_identities", [])
        if not isinstance(identities, list) or any(
            not isinstance(item, dict) or set(item) != {"name", "email"}
            or not all(isinstance(v, str) and v and "\n" not in v for v in item.values())
            for item in identities
        ):
            raise GateError("Invalid public identity policy")
    return rules, identities, source


def load_approvals():
    payload = json.loads((HERE / "privacy_gate_approvals.json").read_text(encoding="utf-8"))
    if not isinstance(payload, dict) or set(payload) != {"schema_version", "entries"} or payload["schema_version"] != 1 or not isinstance(payload["entries"], list):
        raise GateError("Invalid reviewed-content policy")
    approvals = {}
    for entry in payload["entries"]:
        if (not isinstance(entry, dict) or set(entry) != {"path_ref", "content_sha256", "categories", "reason"}
            or not isinstance(entry["path_ref"], str) or not re.fullmatch(r"[0-9a-f]{12}", entry["path_ref"])
            or not isinstance(entry["content_sha256"], str) or not re.fullmatch(r"[0-9a-f]{64}", entry["content_sha256"])
            or not isinstance(entry["reason"], str) or not entry["reason"].strip()
            or not isinstance(entry["categories"], list) or not entry["categories"]
            or any(category not in {"credential", "provider_token", "sensitive_path", "email", "ip_address"} for category in entry["categories"])):
            raise GateError("Invalid reviewed-content policy entry")
        key = (entry["path_ref"], entry["content_sha256"])
        if key in approvals:
            raise GateError("Duplicate reviewed-content policy entry")
        approvals[key] = frozenset(entry["categories"])
    return approvals


def candidate(repo: Path, tree: str | None):
    if tree:
        if not re.fullmatch(r"[0-9a-f]{40}|[0-9a-f]{64}", tree):
            raise GateError("Invalid candidate tree")
        raw = git(repo, "ls-tree", "-r", "-z", "--full-tree", tree)
    else:
        raw = git(repo, "ls-files", "--stage", "--full-name", "-z")
    entries = []
    for record in raw.split(b"\0"):
        if not record:
            continue
        metadata, path = record.split(b"\t", 1)
        mode, oid, stage = metadata.split() if not tree else (metadata.split()[0], metadata.split()[2], b"0")
        if stage != b"0":
            raise GateError("Unresolved index conflicts; resolve them before committing")
        if mode not in {b"100644", b"100755", b"120000"}:
            raise GateError("Unsupported candidate mode; submodules need separate review")
        entries.append((oid.decode("ascii"), path))
    return entries


def lfs_payload(repo: Path, content: bytes) -> bytes:
    if not content.startswith(b"version https://git-lfs.github.com/spec/"):
        return content
    match = re.fullmatch(rb"version https://git-lfs.github.com/spec/v1\noid sha256:([0-9a-f]{64})\nsize ([0-9]+)\n", content)
    if not match:
        raise GateError("Invalid LFS pointer; repair it locally")
    oid = match[1].decode("ascii")
    output = git(repo, "lfs", "env")
    locations = [line.split(b"=", 1)[1] for line in output.splitlines() if line.startswith(b"LocalMediaDir=")]
    if len(locations) != 1:
        raise GateError("Local LFS storage is unavailable")
    payload = (Path(os.fsdecode(locations[0])) / oid[:2] / oid[2:4] / oid).read_bytes()
    if len(payload) != int(match[2]) or hashlib.sha256(payload).hexdigest() != oid:
        raise GateError("Local LFS payload verification failed")
    return payload


def literal_categories(content: bytes, location: str, rules):
    return {
        category for value, category, ignore_case, locations, collapse_whitespace in rules
        if location in locations and scanner.literal_matches(
            content, value, ignore_case, collapse_whitespace
        )
    }


# Binary blobs (GIF/PNG media, compiled output) contain random byte runs that
# satisfy the short text patterns. Only literal rules stay authoritative there.
BINARY_TEXT_CATEGORIES = frozenset({"email", "ip_address"})


def blob_categories(content: bytes, location_type: str = "blob") -> set[str]:
    categories = scanner.scan_content(content, location_type)
    if scanner.is_binary_content(content):
        categories -= BINARY_TEXT_CATEGORIES
    return categories


def value_records(content: bytes, path: str, categories, literals, source: str):
    """Disclose only explicitly requested, detected values as escaped JSON records."""
    patterns = {
        "provider_token": (scanner.PROVIDER_TOKEN_RE, 0),
        "credential": (scanner.CREDENTIAL_RE, 1),
        "email": (scanner.EMAIL_RE, 1),
        "ip_address": (scanner.IPV4_RE, 0),
        "runtime_identifier": (scanner.RUNTIME_IDENTIFIER_RE, 1),
        "private_key": (PEM_BLOCK_RE, 0),
    }
    safe_context = {
        "provider_token": scanner.is_safe_provider_token_match,
        "credential": scanner.is_safe_credential_match,
        "email": scanner.is_safe_email_match,
        "ip_address": scanner.is_safe_ip_match,
    }
    hits = set()
    location_type = "commit" if source == "identity" else "blob"
    for category in categories:
        if category in patterns:
            pattern, group = patterns[category]
            for match in pattern.finditer(content):
                safe = safe_context.get(category)
                if safe is not None:
                    detected = not safe(match)
                else:
                    detected = category in scanner.scan_content(match.group(0), location_type)
                if detected:
                    hits.add((category, match.start(group), match.group(group)))
        if category == "private_key":
            for pattern in (scanner.SSH_KEY_RE, scanner.BASE64_RE):
                for match in pattern.finditer(content):
                    if category in scanner.scan_content(match.group(0), location_type):
                        hits.add((category, match.start(), match.group(0)))
        for value, rule_category, ignore_case, locations, collapse_whitespace in literals:
            if rule_category == category and location_type in locations:
                for match in scanner.literal_occurrences(
                    content, value, ignore_case, collapse_whitespace
                ):
                    hits.add((category, match.start(), match.group(0)))
        if category == "sensitive_path":
            hits.add((category, 0, os.fsencode(path)))
    for category, offset, value in sorted(hits, key=lambda item: (item[1], item[0], item[2])):
        line = content.count(b"\n", 0, offset) + 1
        start = content.rfind(b"\n", 0, offset) + 1
        end = content.find(b"\n", offset)
        context = content[start:end if end >= 0 else len(content)]
        yield {"file": path, "line": line, "category": category,
               "value": value.decode("utf-8", "backslashreplace"),
               "context": context.decode("utf-8", "backslashreplace"), "source": source}


CACHE_NAME = "privacy-gate-cache.json"


def cache_location(repo: Path) -> Path:
    raw = git(repo, "rev-parse", "--path-format=absolute", "--git-path", CACHE_NAME).rstrip(b"\n")
    return Path(os.fsdecode(raw))


def cache_fingerprint(source: bytes) -> str:
    """Invalidate the cache whenever the scanner, gate logic, approvals or rules change."""
    parts = [Path(__file__).read_bytes(), scanner_path.read_bytes(), (HERE / "privacy_gate_approvals.json").read_bytes(), source]
    return hashlib.sha256(b"\0".join(parts)).hexdigest()


def load_cache(path: Path, fingerprint: str):
    """Reviewed cached categories for unchanged path+blob pairs; content addressing keeps it exact."""
    try:
        payload = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {}
    if not isinstance(payload, dict) or payload.get("fingerprint") != fingerprint:
        return {}
    entries = payload.get("entries")
    if not isinstance(entries, dict):
        return {}
    return {
        key: frozenset(value)
        for key, value in entries.items()
        if isinstance(key, str) and isinstance(value, list) and all(isinstance(item, str) and item for item in value)
    }


def save_cache(path: Path, fingerprint: str, entries: dict):
    payload = {"fingerprint": fingerprint, "entries": {key: sorted(value) for key, value in entries.items()}}
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_suffix(path.suffix + ".tmp")
    temporary.write_text(json.dumps(payload, sort_keys=True), encoding="utf-8")
    temporary.chmod(0o600)
    os.replace(temporary, path)


def check(repo: Path, *, tree: str | None = None, rules_path: Path | None = None, matches=None):
    repo = Path(os.fsdecode(git(repo, "rev-parse", "--show-toplevel").rstrip(b"\n")))
    rules, _, policy = rules_for(repo, rules_path)
    findings = []
    approvals = load_approvals()
    cache_file = cache_location(repo)
    fingerprint = cache_fingerprint(policy)
    cached = {} if matches is not None else load_cache(cache_file, fingerprint)
    entries = {}
    dirty = False
    for oid, encoded_path in candidate(repo, tree):
        path = os.fsdecode(encoded_path)
        key = oid + ":" + reference(encoded_path)
        exact = cached.get(key)
        if exact is not None:
            # Unchanged path and unchanged blob under the same scanner, approvals and rules.
            entries[key] = exact
            path_categories = (scanner.scan_content(encoded_path, "blob") | literal_categories(encoded_path, "blob", rules["literals"])) & exact
            if matches is not None:
                matches.extend(value_records(encoded_path, path, path_categories, rules["literals"], "path"))
            findings.extend((category, reference(encoded_path)) for category in sorted(exact))
            continue
        categories = scanner.scan_content(encoded_path, "blob")
        if private_path(path):
            categories.add("sensitive_path")
        # git cat-file reads index object IDs, never worktree bytes or patch lines.
        content = git(repo, "cat-file", "blob", oid)
        categories.update(blob_categories(content))
        approved = approvals.get((reference(encoded_path), hashlib.sha256(content).hexdigest()), ())
        categories.difference_update(approved)
        categories.discard("home_path")
        # Explicit private prohibitions always override public metadata defaults.
        categories.update(literal_categories(encoded_path, "blob", rules["literals"]))
        categories.update(literal_categories(content, "blob", rules["literals"]))
        if any(fnmatch.fnmatchcase(path, pattern) for pattern in rules["path_globs"]):
            categories.add("sensitive_path")
        payload = lfs_payload(repo, content)
        if payload is not content:
            categories.update(blob_categories(payload) - {"home_path"})
            categories.update(literal_categories(payload, "blob", rules["literals"]))
        if matches is not None:
            source = "tree" if tree else "index"
            matches.extend(value_records(content, path, categories, rules["literals"], source))
            if payload is not content:
                matches.extend(value_records(payload, path, categories, rules["literals"], "lfs"))
            path_categories = (scanner.scan_content(encoded_path, "blob") | literal_categories(encoded_path, "blob", rules["literals"])) & categories
            matches.extend(value_records(encoded_path, path, path_categories, rules["literals"], "path"))
        entries[key] = frozenset(categories)
        dirty = True
        findings.extend((category, reference(encoded_path)) for category in sorted(categories))
    if matches is None and (dirty or cached != entries):
        save_cache(cache_file, fingerprint, entries)
    for kind in ("AUTHOR", "COMMITTER"):
        ident = git(repo, "var", "GIT_" + kind + "_IDENT").strip()
        match = re.fullmatch(rb"(.*?) <([^<>\n]+)> [0-9]+ [+-][0-9]{4}", ident)
        if not match:
            raise GateError("Git identity is unavailable")
        name, email = match.group(1, 2)
        identity = name + b" <" + email + b">"
        categories = scanner.scan_content(identity, "commit") - {"email", "home_path"}
        categories.update(literal_categories(identity, "commit", rules["literals"]))
        if matches is not None:
            matches.extend(value_records(identity, "<git-" + kind.lower() + ">", categories, rules["literals"], "identity"))
        findings.extend((category, "identity-" + kind.lower()) for category in sorted(categories))
    return findings


def hook_bytes() -> bytes:
    return b'''#!/bin/sh
# public-privacy-gate v1
hookdir=$(CDPATH= cd -- "$(dirname -- "$0")" && pwd) || exit 2
# Scan again after a preserved hook in case it modifies the index.
python3 "$hookdir/privacy-gate.d/executable_privacy-gate" check || exit $?
if [ -x "$hookdir/pre-commit.privacy-gate-previous" ]; then
    "$hookdir/pre-commit.privacy-gate-previous" "$@" || exit $?
    python3 "$hookdir/privacy-gate.d/executable_privacy-gate" check || exit $?
fi
'''


def hook_directory(repo: Path) -> Path:
    raw = git(repo, "rev-parse", "--path-format=absolute", "--git-path", "hooks").rstrip(b"\n")
    return Path(os.fsdecode(raw))


def owned(hook: Path) -> bool:
    return hook.is_file() and not hook.is_symlink() and hook.read_bytes() == hook_bytes()


def install(repo: Path):
    directory = hook_directory(repo)
    directory.mkdir(parents=True, exist_ok=True)
    hook = directory / "pre-commit"
    backup = directory / BACKUP
    bundle = directory / BUNDLE
    active = owned(hook)
    if hook.exists() or hook.is_symlink():
        if not active:
            if backup.exists() or backup.is_symlink() or bundle.exists():
                raise GateError("Existing installation changed; preserve it and review locally")
            if not hook.is_file() or hook.is_symlink():
                raise GateError("Existing hook needs manual preservation")
    elif backup.exists() or bundle.exists():
        raise GateError("Incomplete installation; review locally")
    # Prepare scanner before touching the active hook. Keep original permissions.
    if not active:
        bundle.mkdir(mode=0o700)
    for name in BUNDLE_FILES:
        source = HERE / name
        if not source.is_file() and name.startswith("executable_"):
            source = HERE / name.removeprefix("executable_")
        target = bundle / name
        if source.resolve() != target.resolve():
            temporary = target.with_suffix(target.suffix + ".new")
            shutil.copyfile(source, temporary)
            temporary.chmod(0o700)
            temporary.replace(target)
    if not active:
        if hook.exists():
            hook.rename(backup)
        with hook.open("xb") as stream:
            stream.write(hook_bytes())
        hook.chmod(0o700)


def uninstall(repo: Path):
    directory = hook_directory(repo)
    hook = directory / "pre-commit"
    if not owned(hook):
        raise GateError("Hook is absent or changed; nothing removed")
    hook.unlink()
    backup = directory / BACKUP
    if backup.exists():
        backup.rename(hook)
    shutil.rmtree(directory / BUNDLE)



def pre_push(repo: Path, records: bytes, rules_path: Path | None = None):
    if git(repo, "rev-parse", "--is-shallow-repository").strip() != b"false":
        raise GateError("Complete outgoing history is required")
    rules = rules_for(repo, rules_path)[0]
    findings = []
    checked_trees = set()
    checked_commits = set()
    for record in records.splitlines():
        fields = record.split()
        if len(fields) != 4:
            raise GateError("Invalid push update")
        _, local, _, remote = fields
        if any(not re.fullmatch(rb"[0-9a-f]{40}|[0-9a-f]{64}", oid) for oid in (local, remote)) or len(local) != len(remote):
            raise GateError("Invalid push object")
        if local == b"0" * len(local):
            continue
        revision = local.decode("ascii")
        git(repo, "rev-parse", revision + "^{commit}")
        # A new remote branch has no remote base; skip history already on any remote-tracking ref.
        revisions = [revision, "--not", "--remotes"] if remote == b"0" * len(remote) else [revision, "^" + remote.decode("ascii")]
        for oid in git(repo, "rev-list", *revisions).splitlines():
            if oid in checked_commits:
                continue
            checked_commits.add(oid)
            commit = oid.decode("ascii")
            tree = git(repo, "rev-parse", commit + "^{tree}").strip().decode("ascii")
            if tree not in checked_trees:
                checked_trees.add(tree)
                findings.extend(check(repo, tree=tree, rules_path=rules_path))
            for fmt, allowed in (("%an <%ae>%n%cn <%ce>", {"email", "home_path"}), ("%B", {"home_path"})):
                content = git(repo, "show", "-s", "--format=" + fmt, commit)
                categories = scanner.scan_content(content, "commit") - allowed
                categories.update(literal_categories(content, "commit", rules["literals"]))
                findings.extend((category, "history") for category in sorted(categories))
    return findings


# --- sanitize: help publish a censored version instead of only blocking ---
PRIVATE_NAMES = {"night_note.md", "review-notes.md", "helper-notes.md", "notes.local.md"}
PRIVATE_SUFFIXES = (".log", ".pid", ".sqlite", ".db")
PLACEHOLDERS = {
    # category: (placeholder, kind of value replaced, what the user enters manually)
    "provider_token": ("<REDACTED_TOKEN>", "provider API token (OpenAI, GitHub, AWS, Google, Slack...)",
                       "your own token for that provider, e.g. exported in the env var the file reads or typed into the untracked original"),
    "credential": ("<API_KEY>", "credential (api_key / password / secret assignment)",
                   "your own key or password, set in the env var named on that line or in the untracked original"),
    "private_key": ("<PRIVATE_KEY>", "private key material",
                    "generate your own key (e.g. `ssh-keygen`) and paste it only into the untracked original"),
    "email": ("<EMAIL>", "email address", "your own email address"),
    "home_path": ("$HOME", "absolute home directory path", "nothing if your shell expands `$HOME`; otherwise your own home path"),
    "ip_address": ("<IP_ADDRESS>", "IP address (non-documentation)", "the IP address of your own host/server"),
    "runtime_identifier": ("00000000-0000-0000-0000-000000000000", "session/runtime UUID",
                           "your own session/runtime id if the tool needs one (often safe to leave)"),
    "private_literal": ("<PRIVATE_VALUE>", "value matched by your private local rules", "your own private value"),
    "private_user_info": ("<private-user-info>", "value loaded from a private literal source", "nothing; keep this value private and out of public files"),
}
PEM_BLOCK_RE = re.compile(rb"-----BEGIN [A-Z0-9 ]*PRIVATE KEY-----.*?(?:-----END [A-Z0-9 ]*PRIVATE KEY-----|\Z)", re.S)


def private_in_nature(path: str) -> bool:
    lower = path.lower()
    name = PurePosixPath(lower).name
    return (
        private_path(path)
        or name in PRIVATE_NAMES
        or name.endswith(PRIVATE_SUFFIXES)
        or lower.startswith(".harness/") and ("status" in name or name.endswith((".json", ".log")))
        or name.startswith(("run-", "run_")) and name.endswith((".sh", ".fish"))
    )


def redact(content: bytes, literals) -> tuple[bytes, set[str]]:
    used = set()
    def sub(pattern, category, text, group=0, keep=None):
        def replace(match):
            if keep and keep(match):
                return match.group(0)
            used.add(category)
            value = PLACEHOLDERS[category][0].encode()
            if group:
                start, end = match.span(group)
                base = match.start()
                whole = match.group(0)
                return whole[:start - base] + value + whole[end - base:]
            return value
        return pattern.sub(replace, text)
    text = sub(PEM_BLOCK_RE, "private_key", content)
    text = sub(scanner.SSH_KEY_RE, "private_key", text)
    text = sub(scanner.PROVIDER_TOKEN_RE, "provider_token", text, keep=scanner.is_safe_provider_token_match)
    text = sub(scanner.CREDENTIAL_RE, "credential", text, 1, scanner.is_safe_credential_match)
    text = sub(scanner.RUNTIME_IDENTIFIER_RE, "runtime_identifier", text, 1,
               lambda m: m.group(1) == b"00000000-0000-0000-0000-000000000000")
    text = sub(scanner.EMAIL_RE, "email", text, keep=scanner.is_safe_email_match)
    text = sub(scanner.HOME_RE, "home_path", text, 0, lambda m: m.group(1).lower() in scanner.SAFE_HOME_USERS)
    text = sub(scanner.IPV4_RE, "ip_address", text, keep=scanner.is_safe_ip_match)
    for value, category, ignore_case, locations, collapse_whitespace in literals:
        if "blob" not in locations:
            continue
        pattern = scanner.literal_pattern(value, ignore_case, collapse_whitespace)
        if pattern is None:
            continue
        placeholder_category = category if category in PLACEHOLDERS else "private_literal"
        text = sub(pattern, placeholder_category, text)
    return text, used

SANITIZED_HEADER = """# Sanitized files

Generated by `privacy-gate sanitize`. Real values are never stored here.

## How to restore

1. Copy each `<name>.example` to `<name>` (for example `cp config.sh.example config.sh`).
2. Replace every placeholder listed below with your own value.
3. Never commit the filled file: the original name is already ignored and untracked.

## Placeholders to fill in

| Placeholder | File: lines | Replaces | What you need to enter |
| --- | --- | --- | --- |
"""


def placeholder_rows(sanitized):
    rows = []
    for path, used, clean in sanitized:
        text = clean.decode("utf-8", "replace").splitlines()
        for category in used:
            value, kind, action = PLACEHOLDERS[category]
            numbers = [str(n) for n, line in enumerate(text, 1) if value in line]
            where = f"`{path}.example`: " + (", ".join(numbers) or "?")
            rows.append(f"| `{value}` | {where} | {kind} | {action} (in `{path}`, copied from `{path}.example`) |")
    return rows


def write_sanitized_doc(repo: Path, sanitized):
    """Create or idempotently update SANITIZED.md; rows for re-sanitized files are replaced, never duplicated."""
    doc = repo / "SANITIZED.md"
    existing = []
    if doc.exists():
        old = doc.read_text(encoding="utf-8").splitlines()
        if "| Placeholder | File: lines | Replaces | What you need to enter |" in old:
            existing = [l for l in old if l.startswith("| `") ]
    fresh = placeholder_rows(sanitized)
    redone = {f"`{path}.example`:" for path, _, _ in sanitized}
    kept = [row for row in existing if not any(f"| {name}" in row for name in redone)]
    rows = []
    for row in kept + fresh:
        if row not in rows:
            rows.append(row)
    doc.write_text(SANITIZED_HEADER + "\n".join(rows) + "\n", encoding="utf-8")


def ignore_entry(repo: Path, path: str, use_exclude: bool):
    target = Path(os.fsdecode(git(repo, "rev-parse", "--git-path", "info/exclude").strip()))
    target = target if target.is_absolute() else repo / target
    if not use_exclude:
        target = repo / ".gitignore"
    line = "/" + path
    existing = target.read_text(encoding="utf-8").splitlines() if target.exists() else []
    if line not in existing:
        target.parent.mkdir(parents=True, exist_ok=True)
        with target.open("a", encoding="utf-8") as handle:
            handle.write(line + "\n")


def sanitize(repo: Path, *, apply: bool, use_exclude: bool, rules_path: Path | None, out):
    repo = Path(os.fsdecode(git(repo, "rev-parse", "--show-toplevel").rstrip(b"\n")))
    rules, _, source = rules_for(repo, rules_path)
    literals = rules["literals"]
    ignored, sanitized, manual = [], [], []
    for encoded in git(repo, "ls-files", "-z", "--cached").split(b"\0"):
        if not encoded:
            continue
        path = os.fsdecode(encoded)
        file = repo / path
        if path.endswith(".example") or path == "SANITIZED.md" or not file.is_file() or file.is_symlink():
            continue
        content = file.read_bytes()
        categories = scanner.scan_content(content, "blob") | literal_categories(content, "blob", literals)
        if private_in_nature(path) or any(fnmatch.fnmatchcase(path, g) for g in rules["path_globs"]):
            ignored.append(path)
            continue
        if not categories or scanner.is_binary_content(content):
            if categories:
                manual.append(path)
            continue
        clean, used = redact(content, literals)
        left = scanner.scan_content(clean, "blob") | literal_categories(clean, "blob", literals)
        if left:
            manual.append(path)
            continue
        sanitized.append((path, sorted(used), clean))
    prefix = "" if out.plain else "🧹 "
    mode = "APPLY" if apply else "DRY-RUN (no changes; rerun with --apply)"
    print(f"{prefix}Privacy gate sanitize: {mode}")
    for path in ignored:
        print(f"{prefix}Ignore + untrack (working copy kept): {path}")
    for path, used, _ in sanitized:
        print(f"{prefix}Sanitize: {path} -> {path}.example (original ignored + untracked); placeholders: {', '.join(PLACEHOLDERS[c][0] for c in used)}")
    for path in manual:
        print(f"{prefix}Manual review needed (could not auto-censor cleanly): {path}")
    if apply:
        for path in ignored:
            ignore_entry(repo, path, use_exclude)
            git(repo, "rm", "--cached", "-q", "--", path)
        for path, used, clean in sanitized:
            (repo / (path + ".example")).write_bytes(clean)
            ignore_entry(repo, path, use_exclude)
            git(repo, "rm", "--cached", "-q", "--", path)
            git(repo, "add", "--", path + ".example")
        if sanitized:
            write_sanitized_doc(repo, sanitized)
            git(repo, "add", "--", "SANITIZED.md")
        if not use_exclude and (ignored or sanitized):
            git(repo, "add", "--", ".gitignore")
        findings = check(repo, rules_path=rules_path)
        status = "clean" if not findings and not manual else "NOT clean"
        print(f"{prefix}Re-scan of staged candidate: {status} ({len(findings)} findings, {len(manual)} manual).")
    print(f"{prefix}History: sanitize never rewrites commits. For local never-pushed branches, rewrite only after you confirm"
          " (e.g. `git rebase -i` or `git filter-repo`); already-pushed history needs Kevin's explicit decision.")
    print(f"{prefix}Placeholders to fill in manually are listed in SANITIZED.md.")
    print(f"{prefix}Next: review `git diff --cached`, commit, run `privacy-gate check`, push only the feature/night branch.")
    return 0 if not manual and (not apply or status == "clean") else 1


def print_value_review(findings, matches, *, plain: bool, details: bool):
    """Bound ASCII-escaped fields to terminal columns without dropping values."""
    width = max(10, min(88, shutil.get_terminal_size(fallback=(80, 24)).columns))
    def field(label, value):
        prefix = "  " + label + ": "
        text = json.dumps(value, ensure_ascii=True) if isinstance(value, str) else str(value)
        room = max(1, width - len(prefix))
        for start in range(0, len(text), room):
            print((prefix if start == 0 else " " * len(prefix)) + text[start:start + room])
    heading = f"Privacy {'BLOCKED' if findings else 'PASS'}: {len(findings)} flags, {len(matches)} matches"
    decoration = "" if plain else "🔒 "
    # Emoji occupies two terminal columns; keep the heading within the same bound.
    room = width - (0 if plain else 3)
    for start in range(0, len(heading), room):
        print(decoration + heading[start:start + room])
    for number, match in enumerate(matches, 1):
        print()
        field("Match", number)
        field("Type", match["category"])
        field("File", match["file"])
        field("Line", match["line"])
        field("Source", match["source"])
        field("Value", match["value"])
        if details:
            field("Context", match["context"])


def remote_is_private(url: str, run=subprocess.run) -> bool:
    """True only when the push target is known private; unknown or public means scan."""
    match = re.match(r"(?:ssh://)?(?:[^@/]+@)?([^/:]+)[:/]([^/]+)/([^/]+?)(?:\.git)?/?$", url)
    if not match:
        return False
    host, owner, name = match.groups()
    try:
        if host == "github.com":
            out = run(["gh", "repo", "view", f"{owner}/{name}", "--json", "isPrivate", "-q", ".isPrivate"],
                      capture_output=True, text=True, timeout=20)
            return out.returncode == 0 and out.stdout.strip() == "true"
        if host == "git.kevin-mok.com":
            out = run(["tea", "api", f"/repos/{owner}/{name}"], capture_output=True, text=True, timeout=20)
            return out.returncode == 0 and json.loads(out.stdout).get("private") is True
    except (OSError, subprocess.SubprocessError, ValueError):
        return False
    return False


def main() -> int:
    parser = SafeParser(description="Local privacy gate: inspect exact staged bytes; explicit --show-values enables private review.")
    parser.add_argument("command", nargs="?", choices=("check", "pre-push", "install", "status", "uninstall", "sanitize"), default="check")
    parser.add_argument("--repo", type=Path, default=Path.cwd())
    parser.add_argument("--tree", help="Exact immutable tree OID for commit-tree callers")
    parser.add_argument("--rules", type=Path, help="Private mode-0600 policy outside repository")
    parser.add_argument("--show-values", action="store_true", help="check only: disclose exact matched values, paths and lines (human-readable; --json for full records)")
    parser.add_argument("--json", action="store_true", help="with --show-values: one pretty-printed JSON document")
    parser.add_argument("--plain", action="store_true")
    parser.add_argument("--details", action="store_true", help="Show only safe categories and hashed location references")
    parser.add_argument("--apply", action="store_true", help="sanitize: make changes (default is dry-run)")
    parser.add_argument("--exclude", action="store_true", help="sanitize: write ignores to .git/info/exclude instead of .gitignore")
    parser.add_argument("--hook-args", nargs=argparse.REMAINDER, help=argparse.SUPPRESS)
    args = parser.parse_args()
    if args.json and not args.show_values:
        parser.error("--json requires --show-values")
    if args.show_values and args.command != "check":
        parser.error("--show-values requires check")
    prefix = "" if args.plain else "🔒 "
    stop = threading.Event()
    started = time.monotonic()
    def progress():
        while not stop.wait(10):
            print(f"{prefix}Privacy gate: checking locally; elapsed {int(time.monotonic()-started)}s", file=sys.stderr, flush=True)
    worker = threading.Thread(target=progress, daemon=True)
    worker.start()
    try:
        if args.command == "sanitize":
            return sanitize(args.repo, apply=args.apply, use_exclude=args.exclude, rules_path=args.rules, out=args)
        if args.command == "install":
            install(args.repo)
            print(prefix + "Privacy gate installed; prior hook preserved.")
        elif args.command == "uninstall":
            uninstall(args.repo)
            print(prefix + "Privacy gate removed; prior hook restored.")
        elif args.command == "status":
            hook = hook_directory(args.repo) / "pre-commit"
            installed = owned(hook) and os.access(hook, os.X_OK)
            current = installed and all((hook.parent / BUNDLE / name).read_bytes() == (HERE / name).read_bytes() for name in BUNDLE_FILES)
            print(prefix + ("Privacy gate active (scanner current)." if current else "Privacy gate inactive or needs reinstall."))
            return 0 if current else 1
        else:
            records = sys.stdin.buffer.read() if args.command == "pre-push" else b""
            matches = [] if args.show_values else None
            # Private push targets skip the scan; public or unknown targets keep it.
            private_push = args.command == "pre-push" and args.hook_args is not None and len(args.hook_args) > 1 and remote_is_private(args.hook_args[1])
            if private_push:
                findings = []
            else:
                findings = pre_push(args.repo, records, args.rules) if args.command == "pre-push" else check(args.repo, tree=args.tree, rules_path=args.rules, matches=matches)
            if matches is not None:
                if args.json:
                    print(json.dumps({"status": "blocked" if findings else "pass",
                                      "finding_count": len(findings), "matches": matches},
                                     indent=2, ensure_ascii=True))
                else:
                    print_value_review(findings, matches, plain=args.plain, details=args.details)
                return 1 if findings else 0
            if findings:
                repair = "Repair pushed history locally and retry." if args.command == "pre-push" else "Repair locally, stage the safe version, and retry."
                print(prefix + f"Privacy gate BLOCKED: {len(findings)} findings. {repair}")
                print(prefix + "Next step: run `privacy-gate sanitize` (dry-run; same as `python3 scripts/executable_privacy-gate sanitize`), "
                      "review, then `privacy-gate sanitize --apply` only if allowed. Do not bypass the gate or skip the push.")
                for category in sorted({item[0] for item in findings}):
                    # Private policy category names are untrusted; never echo them.
                    safe = category if category in {"provider_token", "credential", "private_key", "email", "home_path", "ip_address", "runtime_identifier", "sensitive_path", "private_user_info"} else "private_literal"
                    print(f"{prefix}Category: {safe}")
                if args.details:
                    for _, location in findings:
                        print(f"{prefix}Location reference: {location}")
                return 1
            if args.command == "pre-push":
                if args.hook_args is not None:
                    previous = HERE.parent / "pre-push.privacy-gate-previous"
                    if previous.is_file() and os.access(previous, os.X_OK):
                        result = subprocess.run([str(previous), *args.hook_args], input=records)
                        if result.returncode:
                            return result.returncode
                print(prefix + "Privacy gate PASS: pushed history checked locally.")
            else:
                print(prefix + "Privacy gate PASS: exact candidate checked locally.")
        return 0
    except Exception:
        # Errors can contain Git output, filenames, rules, or interpreter details.
        print(prefix + "Privacy gate ERROR: inspection incomplete; operation refused. Check index conflicts, local objects, private rules and scanner installation locally.", file=sys.stderr)
        return 2
    finally:
        stop.set()
        worker.join()

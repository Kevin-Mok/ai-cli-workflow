#!/usr/bin/env bash
# Interactive OpenDesign Go-Plus setup for OpenCode.
# Stores the API key only in ~/.config/opencode/.env.local (chmod 600).
set -euo pipefail

BASE_URL="https://amr-link.open-design.ai/v1"
CONFIG_DIR="$HOME/.config/opencode"
ENV_FILE="$CONFIG_DIR/.env.local"

if ! command -v opencode >/dev/null 2>&1; then
  echo "ERROR: opencode was not found in PATH." >&2
  exit 1
fi

KEY=""
read -rsp "Paste OpenDesign API key (sk-amr-...): " KEY && echo
if [[ -z "${KEY//[[:space:]]/}" ]]; then
  echo "ERROR: API key cannot be empty." >&2
  exit 1
fi

if (( ${#KEY} > 10 )); then
  MASKED="${KEY:0:6}...${KEY: -4}"
else
  MASKED="***"
fi
echo "Using OpenDesign API key ${MASKED} (masked)."

mkdir -p "$CONFIG_DIR"
chmod 700 "$CONFIG_DIR" 2>/dev/null || true

TMP_ENV="$(mktemp "$CONFIG_DIR/.env.local.XXXXXX")"
chmod 600 "$TMP_ENV"
if [ -f "$ENV_FILE" ]; then
  grep -v -E '^[[:space:]]*(export[[:space:]]+)?OPENDESIGN_API_KEY=' \
    "$ENV_FILE" > "$TMP_ENV" || true
fi
QUOTED_KEY="$(printf '%q' "$KEY")"
printf "export OPENDESIGN_API_KEY=%s\n" "$QUOTED_KEY" >> "$TMP_ENV"
mv "$TMP_ENV" "$ENV_FILE"
chmod 600 "$ENV_FILE"
unset KEY QUOTED_KEY

RC_LINE='[ -f "$HOME/.config/opencode/.env.local" ] && . "$HOME/.config/opencode/.env.local"'
for rc in "$HOME/.bashrc" "$HOME/.zshrc"; do
  if [ -f "$rc" ]; then
    if ! grep -Fq '.config/opencode/.env.local' "$rc"; then
      printf '\n# OpenDesign Go-Plus API key (untracked local env)\n%s\n' \
        "$RC_LINE" >> "$rc"
      echo "Added local env source to $rc"
    fi
  fi
done

FISH_RC="$HOME/.config/fish/config.fish"
if [ -f "$FISH_RC" ] && ! grep -Fq '.config/opencode/.env.local' "$FISH_RC"; then
  cat >> "$FISH_RC" <<'FISH_RC_EOF'

# OpenDesign Go-Plus API key (untracked local env)
if test -f "$HOME/.config/opencode/.env.local"
    source "$HOME/.config/opencode/.env.local"
end
FISH_RC_EOF
  echo "Added local env source to $FISH_RC"
fi

. "$ENV_FILE"

CONFIG_FILE="${OPENCODE_CONFIG:-}"
if [ -z "$CONFIG_FILE" ]; then
  if [ -f "$CONFIG_DIR/opencode.json" ]; then
    CONFIG_FILE="$CONFIG_DIR/opencode.json"
  elif [ -f "$CONFIG_DIR/opencode.jsonc" ]; then
    CONFIG_FILE="$CONFIG_DIR/opencode.jsonc"
  else
    CONFIG_FILE="$CONFIG_DIR/opencode.json"
  fi
fi

BACKUP_FILE=""
if [ -f "$CONFIG_FILE" ]; then
  BACKUP_FILE="${CONFIG_FILE}.bak.$(date -u +%Y%m%dT%H%M%SZ)"
  n=1
  while [ -e "$BACKUP_FILE" ]; do
    BACKUP_FILE="${CONFIG_FILE}.bak.$(date -u +%Y%m%dT%H%M%SZ).${n}"
    n=$((n + 1))
  done
  cp -p "$CONFIG_FILE" "$BACKUP_FILE"
  echo "Backed up OpenCode config to $BACKUP_FILE"
fi

python3 - "$CONFIG_FILE" "$BASE_URL" <<'PY'
import json
import os
import sys

path, base_url = sys.argv[1], sys.argv[2]
ECO_NAME = "DeepSeek V4.1 Flash Eco (Go-Plus)"
FLASH_NAME = "DeepSeek V4.1 Flash (Go-Plus)"


def strip_jsonc(text):
    out, i, n = [], 0, len(text)
    in_str = esc = False
    while i < n:
        c = text[i]
        if in_str:
            out.append(c)
            if esc:
                esc = False
            elif c == "\\":
                esc = True
            elif c == '"':
                in_str = False
            i += 1
            continue
        if c == '"':
            in_str = True
            out.append(c)
            i += 1
            continue
        if c == "/" and i + 1 < n and text[i + 1] == "/":
            i += 2
            while i < n and text[i] not in "\r\n":
                i += 1
            continue
        if c == "/" and i + 1 < n and text[i + 1] == "*":
            i += 2
            while i + 1 < n and not (text[i] == "*" and text[i + 1] == "/"):
                if text[i] in "\r\n":
                    out.append(text[i])
                i += 1
            i += 2
            continue
        out.append(c)
        i += 1
    cleaned = "".join(out)
    res, i, n = [], 0, len(cleaned)
    in_str = esc = False
    while i < n:
        c = cleaned[i]
        if in_str:
            res.append(c)
            if esc:
                esc = False
            elif c == "\\":
                esc = True
            elif c == '"':
                in_str = False
            i += 1
            continue
        if c == '"':
            in_str = True
            res.append(c)
            i += 1
            continue
        if c == ",":
            j = i + 1
            while j < n and cleaned[j] in " \t\r\n":
                j += 1
            if j < n and cleaned[j] in "}]":
                i += 1
                continue
        res.append(c)
        i += 1
    return "".join(res)


raw = open(path, encoding="utf-8").read() if os.path.exists(path) else "{}"
try:
    doc = json.loads(raw)
except json.JSONDecodeError:
    doc = json.loads(strip_jsonc(raw) or "{}")
if not isinstance(doc, dict):
    raise SystemExit("OpenCode config must be a JSON object")

schema = str(doc.get("$schema") or "")
is_v2 = ("providers" in doc) or ("/v2/" in schema)
if is_v2:
    providers = doc.setdefault("providers", {})
    if not isinstance(providers, dict):
        raise SystemExit("providers must be an object")
    providers["opendesign"] = {
        "name": "OpenDesign Go-Plus",
        "env": ["OPENDESIGN_API_KEY"],
        "package": "@opencode/ai/providers/openai-compatible",
        "settings": {"baseURL": base_url},
        "models": {
            "deepseek-v4.1-flash-eco": {
                "modelID": "deepseek-v4.1-flash-eco",
                "name": ECO_NAME,
                "capabilities": {"tools": True, "input": ["text"],
                                 "output": ["text"]},
                "limit": {"context": 128000, "input": 112000,
                          "output": 16000},
            },
            "deepseek-v4.1-flash": {
                "modelID": "deepseek-v4.1-flash",
                "name": FLASH_NAME,
                "capabilities": {"tools": True, "input": ["text"],
                                 "output": ["text"]},
                "limit": {"context": 128000, "input": 112000,
                          "output": 16000},
            },
        },
    }
else:
    providers = doc.setdefault("provider", {})
    if not isinstance(providers, dict):
        raise SystemExit("provider must be an object")
    providers["opendesign"] = {
        "name": "OpenDesign Go-Plus",
        "npm": "@opencode/ai/providers/openai-compatible",
        "options": {
            "baseURL": base_url,
            "apiKey": "{env:OPENDESIGN_API_KEY}",
        },
        "models": {
            "deepseek-v4.1-flash-eco": {
                "name": ECO_NAME,
                "tool_call": True,
                "limit": {"context": 128000, "input": 112000,
                          "output": 16000},
            },
            "deepseek-v4.1-flash": {
                "name": FLASH_NAME,
                "tool_call": True,
                "limit": {"context": 128000, "input": 112000,
                          "output": 16000},
            },
        },
    }

tmp = path + ".tmp"
with open(tmp, "w", encoding="utf-8") as fh:
    json.dump(doc, fh, indent=2)
    fh.write("\n")
if os.path.exists(path):
    os.chmod(tmp, os.stat(path).st_mode & 0o777)
os.replace(tmp, path)
print("Merged OpenDesign provider into %s (%s schema)" % (
    path, "v2" if is_v2 else "v1"))
PY

echo
echo "Restarting OpenCode background service to load OPENDESIGN_API_KEY..."
if ! opencode service restart >/dev/null 2>&1; then
  echo "WARN: could not restart the OpenCode background service." >&2
fi

echo
echo "Checking OpenDesign models..."
MODELS_OUT="$(opencode models 2>&1 || true)"
if ! printf '%s\n' "$MODELS_OUT" | grep -q '^opendesign/'; then
  MODELS_OUT="$(opencode --standalone models 2>&1 || true)"
fi
if printf '%s\n' "$MODELS_OUT" | grep -q '^opendesign/'; then
  printf '%s\n' "$MODELS_OUT" | grep '^opendesign/' || true
else
  echo "WARN: OpenDesign models were not listed; continuing to live smoke test." >&2
fi

echo
echo "Running live OpenDesign smoke test..."
set +e
SMOKE_OUT="$(opencode run -m opendesign/deepseek-v4.1-flash-eco "Reply with only GO-CHECK-218. Do not use tools." 2>&1)"
SMOKE_RC=$?
set -e
if [ "$SMOKE_RC" -ne 0 ] || ! printf '%s' "$SMOKE_OUT" | grep -q 'GO-CHECK-218'; then
  if printf '%s' "$SMOKE_OUT" | grep -q 'missing_api_key\|missing or invalid authorization header'; then
    # A background service started before the key was exported keeps the old
    # environment; retry with a private server that inherits this shell's env.
    echo "Background service lacks OPENDESIGN_API_KEY; retrying with --standalone." >&2
    set +e
    SMOKE_OUT="$(opencode --standalone run -m opendesign/deepseek-v4.1-flash-eco "Reply with only GO-CHECK-218. Do not use tools." 2>&1)"
    SMOKE_RC=$?
    set -e
  fi
fi
printf '%s\n' "$SMOKE_OUT"
if [ "$SMOKE_RC" -ne 0 ] || ! printf '%s' "$SMOKE_OUT" | grep -q 'GO-CHECK-218'; then
  echo "ERROR: live smoke test failed; default OpenCode model and ai-pace lanes were left unchanged." >&2
  if [ -n "$BACKUP_FILE" ]; then
    echo "Config backup: $BACKUP_FILE" >&2
  fi
  exit 1
fi

echo "OpenDesign Go-Plus smoke test passed (GO-CHECK-218)."
echo "Default model and ai-pace lanes unchanged."

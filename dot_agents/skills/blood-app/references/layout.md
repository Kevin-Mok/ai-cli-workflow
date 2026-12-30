# Layout and manifest templates

Exact shapes from `bond`, `bitty`, `banger`, `bring`, `bvid`, `bcsv`, `bdu`, `blood-loc`, `bls`, `burst`. Copy the closest one; do not invent a new manifest vocabulary.

## Workspace

`workspace.blood` at the root, with an explicit pin. Replace this example with the version verified for your dependencies.

```blood
/// <name>: <one line>. `core/` holds the logic, `app/` the window, `native/` the C boundary.
Workspace {
    toolchain: "0.0.25"
    // Ours first, then vendored Blood packages copied into pkg/ by scripts/vendor.
    members: ["core", "native", "app", "pkg/ui", "pkg/verify"]
}
```

- `members` are relative directories, one package each.
- Vendored packages go under `pkg/` (bond, blooddisk, banger, bring) or `vendor/` (bitty); `scripts/vendor` copies them in and `.gitignore` excludes the folder.
- A single-root package (`bls`, `burst`, `bssh`) can skip the workspace and put `toolchain` in `package.blood`, but the full workspace split is the default for a rewrite.

## Package manifests

Core, no effects or C:

```blood
/// `<name>core`: <what it owns>. No drawing code.
Package {
    name: "<name>core"
    version: "0.1.0"
}
```

App, the only package with an entry:

```blood
Package {
    name: "<name>"
    version: "0.1.0"
    entry: "<name>.main"
    deps: [
        Dep { name: "<name>core" }
        Dep { name: "<name>native", allow_ffi: true }
        Dep { name: "ui", allow_ffi: true }
    ]
    ffi: Ffi {}
}
```

Native, the only package that lists C:

```blood
/// `<name>native`: the only package that talks to C.
Package {
    name: "<name>native"
    version: "0.1.0"
    ffi: Ffi {
        symbols: ["<name>_*"]
        linux: Link {
            c_sources: ["shim.c"]
            include_dirs: ["third_party/lib"]
            c_flags: ["-O2"]
            libs: ["X11", "Xext", "m"]
        }
    }
}
```

Single-binary app (Blood `apps/` shape):

```blood
/// `<name>`: <what it is> over `pkg/<dep>`.
Package {
    name: "<name>"
    src: "."
    entry: "<name>.main"
    deps: [Dep { name: "walk", caps: [.Env, .Fs], allow_ffi: true }]
    ffi: Ffi {}
}
```

Rules:

- `src: "."` only when source files sit at the package root, as in `apps/bcsv` and `apps/bdu`.
- `caps` limits host access. Give a dependency the narrow set it needs (`.Fs`, `.Env`, `.Tty`); use `caps: []` for pure libraries like `csv`.
- `allow_ffi: true` appears on deps that reach C. Keep it off everything else.
- `ffi: Ffi {}` is needed even with no symbols when `std.os.Libc` is used; keep the comment that explains why.
- Vendored packages that define no entry get `caps: []` and optionally `test_caps`.

## Tests and batches

Unit tests are siblings:

```text
app/grid.blood
app/grid_tests.blood
```

Test titles are sentences, one fact per `assert`, real data:

```blood
test "a body edit keeps the sig hash" {
    assert edit_keeps_hash("a")
}
```

When app tests must not block release builds, copy bitty's batch split:

```blood
batches: [
    Batch { name: "app", include: ["app/*.blood"], exclude: ["app/*_tests.blood"] }
    Batch { name: "tests", marks: [.Test, .Leaf], include: ["app/*_tests.blood"] }
]
```

Parity and integration tests that shell out or drive a real tool live in `tests/` (bitty, bls) and are not Blood unit tests. Name them after the upstream behaviour: `du_ncdu_tests.blood`, `cli_path_fidelity_tests.blood`, `release.sh`.

## Scripts

Executable extensionless bash scripts in `scripts/`:

| Script | Job |
|---|---|
| `check FILE MIN` | type-check, lint, run the sibling tests, print `PASS FILE N tests` |
| `build` | resolve clang, build the entry, optionally `--check` |
| `vendor` | copy pinned Blood packages into `pkg/` and apply `patches/` |
| `cc` | clang wrapper with the project's `*_CLANG` override |
| `card` / `merge-card` | run one plan card in a worktree; merge it |
| `fixtures` | generate local test media, never user data |
| `gauntlet` / `smoke` | full gate and manual checks |

Templates: [gates.md](gates.md). Keep `-h|--help`, exit 2 on usage errors, and one PASS/FAIL line as the last output.

`blooddisk` is the outlier: `Makefile` targets `setup test check dev desktop package`, helpers under `tools/`. Only copy that for an app with generated assets or desktop packaging.

## Planning and docs

| Path | Holds |
|---|---|
| `plans/<name>.md` | decision-complete plan, measured facts, design, contract, worker cards with done-checks |
| `prompts/<name>-card.md` | the worker prompt that runs one card |
| `docs/postmortem/YYYY-MM-DD-slug.md` | a surprise, its cause and the fix |
| `docs/smoke-tests.md` | every manual check and its expected output |
| `docs/performance.md` / `docs/benchmarks.md` | measured numbers with the method |
| `docs/handoffs/YYYY-MM-DD-*.md` | session handoff notes |
| `assets/` | README screenshots captured by a script, not hand-placed private data |

## Local AGENTS.md

Only bond keeps a root `AGENTS.md`, but a rewrite with traps should keep one:

```markdown
# <name> agent notes

- Toolchain is pinned to Blood X.Y.Z. The compiler is `~/.blood/bin/blood`; scripts export
  `BLOOD_TOOLCHAIN="${BLOOD_TOOLCHAIN:-X.Y.Z}"`.
- `pkg/` is generated by `scripts/vendor` and never edited; upstream changes go in `patches/`.
- Done command: `scripts/check FILE MIN`; it prints `PASS FILE N tests`.
- A card edits only its named file and its sibling `_tests.blood`, sees RED, then writes the least code.
- Tests write only in `std.r#test.TempDir`; never open the user's real files or folders.
- `origin` is <url>; only the orchestrator pushes.
```

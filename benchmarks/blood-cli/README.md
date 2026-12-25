# Blood CLI drop-ins vs classic tools

This document records one local benchmark pass of the Blood command-line tools
against the classic tools they replace. It helps you see where the Blood
drop-ins are faster, where they are not, and which outputs are not identical.
Run the commands in **Reproducing** on a quiet machine to refresh the numbers;
medians are milliseconds, lower is better, and ratio is classic time divided by
Blood time (above 1.00× means Blood ran faster).

## Environment

| Item | Value |
|---|---|
| Host CPU | AMD Ryzen 5 5500, 12 threads |
| Kernel | 6.8.0-155-generic (Ubuntu 24.04) |
| Hyperfine | 1.18.0 |
| Date | 2026-12-24 |
| Warmup / runs | 2 / 8 (10 for `diff`) |
| Clock | wall time, warm cache, process startup included |

Classic tools: GNU coreutils 9.4 (`wc`, `sort`, `du`, `sha256sum`), GNU sed 4.9,
GNU diffutils 3.10, GNU awk 5.2.1, `jq` 1.7, `ripgrep` 14.1.0, `fdfind` 9.0.0.

Blood tools: `bdiff` 0.2.3, `bsort` 0.1.1, `bgrep` 0.1.9, `bfd` 0.1.5,
`bdu` 0.1.3, `bjq` 0.1.2, `bawk` 0.1.3 from official release archives.
`bwc` 0.1.0, `bhash` 0.1.0, `bsed` 0.1.0 and `bbat` 0.1.0 were built from
`anomalyco/blood` commit `edaac491` with Blood 0.0.22 and clang 18, because
those four had no release archive at the time.

## Results

| Bench | Classic median | Classic min | Blood median | Blood min | Ratio | Runs |
|---|---:|---:|---:|---:|---:|---:|
| `wc -w` | 239.40 ms | 234.03 ms | 7.76 ms | 6.75 ms | **30.83×** | 8/8 |
| `sed s/the/THE/g` | 113.24 ms | 109.73 ms | 12.77 ms | 10.63 ms | **8.86×** | 8/8 |
| `du -sh` | 196.15 ms | 189.88 ms | 24.45 ms | 22.96 ms | **8.02×** | 8/8 |
| `cat` | 6.14 ms | 5.84 ms | 0.84 ms | 0.70 ms | **7.34×** | 8/8 |
| `awk -F, END{print NR}` | 8.38 ms | 7.71 ms | 1.30 ms | 1.24 ms | **6.45×** | 8/8 |
| `sort` | 20.23 ms | 19.26 ms | 6.68 ms | 6.16 ms | **3.03×** | 8/8 |
| `diff -u` | 6.10 ms | 5.86 ms | 2.11 ms | 1.71 ms | **2.89×** | 10/10 |
| `fd -t f '*.md'` | 8.82 ms | 8.16 ms | 3.60 ms | 3.34 ms | **2.45×** | 8/8 |
| `rg -n blood` | 15.61 ms | 14.00 ms | 8.93 ms | 8.10 ms | **1.75×** | 8/8 |
| `jq '.formulae\|length'` | 202.72 ms | 200.09 ms | 148.79 ms | 145.18 ms | **1.36×** | 8/8 |
| `sha256sum` | 91.36 ms | 88.22 ms | 85.03 ms | 83.34 ms | **1.07×** | 8/8 |
| `wc -l` | 7.62 ms | 7.44 ms | 7.26 ms | 6.37 ms | **1.05×** | 8/8 |

Blood was faster in all twelve rows. The two sub-1.10× rows (`wc -l`,
`sha256sum`) are within a few milliseconds and should be read as parity, not a
win.

## Workloads

All inputs are real files already on this machine, not synthetic fixtures,
except `corpus.txt`, which is a concatenation of every git-tracked file in
`linux-config`.

| Bench | Input | Size |
|---|---|---|
| `wc -l`, `wc -w`, `sed`, `cat` | `corpus.txt`: all tracked `linux-config` files concatenated | 34 MiB, 518,777 lines |
| `sort` | `paths.txt`: `find ~/coding -maxdepth 4 -type f` (first 200,000) | 5.2 MiB, 75,120 paths |
| `diff` | `sources.json` at `HEAD~60` vs `HEAD` in `linux-config` | 1.1 MiB each |
| `sha256sum` | `cursor_2.1.50_amd64.deb` | 134 MiB |
| `rg` | whole `linux-config` tree, pattern `blood` | 9 hits |
| `fd` | whole `linux-config` tree, `-t f '\.md$'` | 2,142 files |
| `du` | `~/coding/firstmate` | 1.6 GiB |
| `jq` | `~/.cache/Homebrew/api/formula.jws.json` | 26 MiB |
| `awk` | Android Studio open-telemetry metrics CSV | 2.4 MiB, 29,782 rows |

## Output parity

Checked by comparing stdout bytes, hashes or record counts before timing.

| Bench | Result |
|---|---|
| `wc -l`, `wc -c` | Identical: 518,777 lines, 35,296,649 bytes |
| `wc -w` | **Differs on Unicode text**: classic 3,304,501 words, Blood 3,301,079 words, 0.10% lower |
| `wc -w` on ASCII paths | Identical: 75,165 words |
| `sort` | Identical (md5 of both outputs matched, `LC_ALL=C`) |
| `sed` | Identical (md5 matched) |
| `cat` | Identical (md5 matched) |
| `sha256sum` | Identical digest `04a5c3a3…ad4d` |
| `awk` | Identical row count and field value |
| `jq` | Identical output |
| `du -sh` | Identical total `1.6G` |
| `fd` | Same count, 2,142 paths |
| `rg` | Same count, 9 matching lines |
| `diff -u` | Same 433 hunks; only leading-space spacing of context lines differs from GNU diff |

## Caveats

- Single host, warm cache, desktop load not gated. There is no A/A control and no
  `max_load` guard, so treat these as exploratory numbers, not publishable
  receipts. The 30.83× `wc -w` row is the least conservative number here.
- Startup cost is included. For inputs this small, a few milliseconds of launch
  time moves the ratio more than the algorithm.
- `bwc -w` uses a different Unicode word-boundary definition; do not swap it in
  where exact word counts matter.
- `bdiff` output is not byte-identical to GNU diff even though the hunks match.
- `bbat` was measured with output redirected, where it behaves like `cat`; an
  interactive terminal adds syntax highlighting and costs more.
- `bdu` cannot reproduce `du -d 1` or `du -a` per-path listings (`--flat` prints
  only a header upstream). Only `du -s`-shaped totals were measured, and the local
  `du` function falls back to GNU `du` for depth/all flags.
- `bhash` is upstream pre-alpha and uses unaudited crypto; `bwc`, `bhash`,
  `bsed`, `bbat` came from source at a pinned commit, not release archives.
- No Blood `tree`, `tokei`, `cut`/`paste`, `uniq` or `curl` equivalents exist
  upstream, so those were not benchmarked.

## Reproducing

Build the corpus, path list and diff pair:

```sh
mkdir -p /tmp/opencode/bench && cd /tmp/opencode/bench
git -C ~/linux-config ls-files -z | xargs -0 -I{} cat ~/linux-config/{} > corpus.txt
find ~/coding -maxdepth 4 -type f | head -200000 > paths.txt
git -C ~/linux-config show HEAD~60:dot_agents/skills/postmortem-memory-fix/sources.json > dA.txt
git -C ~/linux-config show HEAD:dot_agents/skills/postmortem-memory-fix/sources.json > dB.txt
```

Run one pair (repeat for each row, swapping the two commands):

```sh
hyperfine --warmup 2 --runs 8 --style none \
  "wc -w /tmp/opencode/bench/corpus.txt" \
  "bwc -w /tmp/opencode/bench/corpus.txt"
```

`diff` returns exit 1 on differing files, so add `--ignore-failure` for that row.
Use `--export-json NAME.json` to keep raw times.

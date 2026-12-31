# Bloodshot commands

Read this when you are about to run the tool. Every row comes from the launcher
`official/bloodshot/scripts/bloodshot`; the upstream guide
`official/bloodshot/skills/bloodshot/SKILL.md` says when to reach for each one.

| Command | Prints or writes |
|---|---|
| `./scripts/bloodshot help` | every route, grouped under Films and Studio |
| `./scripts/bloodshot list --names` | every runnable film, one line each |
| `./scripts/bloodshot catalog "Scene3D.diffuser" --limit 3 --json` | the soft-edged light's `signature` and `///` contract at `source` |
| `./scripts/bloodshot probe --json` | engine limits, materials, transfer and camera |
| `./scripts/bloodshot build <example>` | `target/<example>` |
| `./scripts/bloodshot verify <example> [--json] [--fail-fast]` | `CLEAN` from the CPU verifier, building first if stale |
| `./target/<example> --lint --json` | up to 64 defects in one pass; `--from`, `--to`, `--loop` |
| `./target/<example> --dump-layout f90 --json` | `frame: 90`, `time_ns`, `beat` without rendering |
| `./scripts/bloodshot params <example>` | the typed controls; then `--set NAME=VALUE` without rebuilding |
| `./target/<example> --stills target/pass --at f0,f30,f60` | one PNG per frame; `--crop` and `--pick x,y` for detail |
| `./scripts/bloodshot render <example> [out.mp4] [--from f30 --to f150]` | the film; the end frame is exclusive |
| `./scripts/bloodshot proof <example> <out-stem>` | contact sheet, timings, frame hashes, optional replay |
| `./scripts/bloodshot golden [<film>\|--all] [--update]` | 960x540 beat fingerprints and exact GPU repeats |
| `./scripts/bloodshot qa [args...]` | photosensitivity, picture-health and audio verdicts as JSON |
| `./scripts/bloodshot frames cut.mp4 --at f0,f30,f60 --out picks.png --json` | stills read back from the delivered file |
| `./scripts/bloodshot diff a.png b.png --out diff.png --json` | RGB, PSNR and mismatch bounds between two pictures |
| `./scripts/bloodshot image flash-limit --in DIR --out DIR --mode contrast` | a flash-safe copy of a frame sequence |
| `./scripts/bloodshot qa --audio loop.wav --loop` | a doubled loop's loudness and seam |
| `bloodshot --version` | the installed build; a source build prints `0.0.0-local` (`official/bloodshot/src/cli/bloodshot.blood`) |

Films live under `src/examples/flagship/` in a checkout, and a film there needs a
unique short name, its own `namespace`, a leading `///` sentence and distinct
`target/` output names
(`official/bloodshot/skills/bloodshot/references/first-film.md`).

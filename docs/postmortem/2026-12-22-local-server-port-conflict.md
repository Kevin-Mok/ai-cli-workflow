# Postmortem: `pnpm start` died on a busy port

Local dev server refused to boot because port 3000 was already served by nginx. Fixed with one wrapper that picks a free port for both `pnpm start` and `pnpm dev`.

Status: resolved.

## Symptom and impact

- `pnpm start` exited immediately: `Error: listen EADDRINUSE: address already in use 127.0.0.1:3000`.
- Impact: the card could not be previewed at all. No data lost.
- `pnpm dev` had the same latent failure mode: `next dev` defaults to port 3000.

## Evidence

- `ss -ltnp 'sport = :3000'` showed a listener with no local process owner visible to the user.
- `curl -D- http://127.0.0.1:3000/` answered `HTTP/1.1 200 OK` with `Server: nginx/1.27.5`, so a system nginx site owns the port.
- `PORT=3001 node scripts/serve-static.mjs` served the export with `200`, so the app and export were healthy; only port choice was wrong.

## Cause

`scripts/serve-static.mjs` bound exactly `3000` (or `PORT`) with no fallback. Nothing checked the port before listening, and `next dev` had the same default. The project assumed a free 3000 on every machine.

## Remedy

- `scripts/free-port.mjs`: `isPortFree` and `findFreePort` probe ports by binding, then scan upward (default 50 tries).
- `scripts/serve.mjs`: one wrapper for both workflows. `static` serves `out/`; `dev` runs `next dev` on the chosen port. Busy ports auto-advance and the actual URL is printed. `--strict-port` fails instead. Missing `out/index.html` and missing `node_modules/next` fail with actionable messages.
- `package.json`: `dev` and `start` both use `scripts/serve.mjs`; `test` runs the wrapper tests.

## Verification

- `pnpm test`: 6 tests pass, including auto-port static serve returning `200` and `ENOPORT`.
- `pnpm start` with nginx on 3000 printed `Port 3000 is busy, using 3001.` and served `200` at `http://127.0.0.1:3001/`.
- `pnpm dev` printed `Port 3000 is busy, using 3002.`; Next reported `Ready`, and the page returned `200`.
- Boot failures in a copy without `out/` or `node_modules/` exited `3` with `Run "pnpm build"` and `Run "pnpm install"` messages.
- `--strict-port` on busy 3000 exited `3`; `node scripts/free-port.mjs --port 3000` printed `3001`.

## Remaining limits

- The Windows delivery path still uses `scripts/serve-export.ps1` with a fixed `PORT` (default 3000); it was not changed in this fix.
- A port can be taken between the probe and the real listen; the window is small and `next dev` would then report its own bind error.
- Tests use randomly chosen high ports; a rare collision would fail a test, not change behavior.

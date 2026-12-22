# Postmortem: ranger previews never ran

ranger's preview script had a shell syntax error, so it exited before doing any work. Fixed in `4bfadfc1` and applied live.

Status: resolved.

## Symptom and impact

- Images, archives, PDFs and highlighted code had no script-generated preview in ranger.
- No error was visible. Bash exits 2 on a syntax error, and ranger reads exit 2 as "show the plain file".
- No data was lost. How long it was broken is not known.

## Evidence

- `bash -n ~/.config/ranger/scope.sh`: `line 99: syntax error near unexpected token ')'`.
- Running the script on a PNG with previews enabled exited 2; the expected code is 7.
- `command -v highlight` found nothing, so text highlighting would have failed even without the syntax error.

## Cause

The `json)` case in `handle_extension` had no closing `;;`, and neither did `js)`. No test ran or parsed the script. The missing tool was hidden by the fallback to exit 2.

## Remedy

- Added the missing `;;` terminators.
- Replaced `highlight` with `bat --color=always --style=plain --paging=never`.
- Added `tests/test_ranger_scope.py`.

## Verification

- The new test failed before the fix (`2 != 5`) and passes after it.
- On the live script, `bash -n` exits 0, a Python file prints coloured text, and a PNG exits 7.

## Remaining limits

- Not checked by eye inside a running ranger.
- `exiftool`, `mediainfo`, `atool` and `highlight` are not installed; those branches fall through to later handlers.

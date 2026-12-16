# Reproduce the PheedLoop comparison

These offline checks verify the pinned inputs, apply the two-line change to a private copy and compare the rebuilt PDF, extracted text and 200 DPI preview with v1. The earlier packet stays read-only.

Use fish in `/home/kevin/coding/firstmate/data/2026-12-11-resume-recruiter-night/cases/pheedloop-49014` without sudo. Stop on any failing command. Use the recorded pdfTeX 1.40.25 (TeX Live 2023/Debian), Poppler 24.02.0 and Node v22.15.0 with the installed portfolio reference. The temporary directory stays under this case. Inspect it locally and keep it private.

## Check the inputs

sha256sum --check --quiet SHA256SUMS

Expected output is empty on success. This covers the frozen employer text, original packet and artifacts, tracked and approved banks, layout dependencies, both screen images, delta and v1 outputs. The recorded manifest SHA-256 is `93fa2ba9ce9ca0f30d2a63c1244655f9462f963b02b0fb6da589514e93a8f524`.

## Rebuild from the exact baseline


umask 077

set scratch (mktemp -d "$PWD/replay.XXXXXXXX")

cp /home/kevin/coding/firstmate/data/2026-12-10-budgeted-night/artifacts/pheedloop--49014/resume.tex "$scratch/resume.tex"

env TMPDIR="$scratch" patch --batch --fuzz=0 "$scratch/resume.tex" < delta.diff

cmp "$scratch/resume.tex" v1/resume.tex

env -C "$scratch" TMPDIR="$scratch" TEXMFVAR="$scratch/.texmf-var" TEXMFCONFIG="$scratch/.texmf-config" SOURCE_DATE_EPOCH=1797033942 FORCE_SOURCE_DATE=1 TZ=UTC pdflatex -no-shell-escape -interaction=nonstopmode -halt-on-error -file-line-error -jobname=resume '\pdftrailerid{}\input{resume.tex}' > "$scratch/pass1.txt"

env -C "$scratch" TMPDIR="$scratch" TEXMFVAR="$scratch/.texmf-var" TEXMFCONFIG="$scratch/.texmf-config" SOURCE_DATE_EPOCH=1797033942 FORCE_SOURCE_DATE=1 TZ=UTC pdflatex -no-shell-escape -interaction=nonstopmode -halt-on-error -file-line-error -jobname=resume '\pdftrailerid{}\input{resume.tex}' > "$scratch/pass2.txt"

cmp "$scratch/resume.pdf" v1/resume.pdf

Expected output identifies the one file patched. Both comparisons exit 0 silently. The two builds use a fixed UTC timestamp, no shell escape and no path-dependent PDF trailer ID.

## Verify the render


pdfinfo "$scratch/resume.pdf" | grep -E '^(Pages|Page size|Form|JavaScript):'

env TMPDIR="$scratch" python3 -B ../../job-search-night/scripts/check-resume-layout.py --portfolio-root /home/kevin/coding/portfolio-site "$scratch/resume.pdf"

pdftotext -layout "$scratch/resume.pdf" "$scratch/resume-text.txt"

cmp "$scratch/resume-text.txt" v1/resume-text.txt

pdftoppm -singlefile -f 1 -l 1 -r 200 -png "$scratch/resume.pdf" "$scratch/resume-preview"

cmp "$scratch/resume-preview.png" v1/resume-preview.png

sha256sum "$scratch/resume.pdf" "$scratch/resume-preview.png" "$scratch/resume-text.txt"

Expect one 612 × 792 pt Letter page, no form or JavaScript, top 48.95 pt and bottom 32.78 pt. All comparisons should exit 0 silently. Check the three hashes against the v1 entries in `v1/verification.json`. Poppler wraps “retaining” across lines in both versions. Compare the raw text byte for byte before joining that line for claim matching.

## Confirm the wording

Compare `official-description.txt` line 19 to `requirements.json` PL01 through PL04. Read the approved crosswalk at lines 377–385 and the tracked selection at lines 1307–1319. Check the matching project, date, file, commit and exact approved R096-B01 sentence in `approved-claims.json`. Compare each of the 12 unchanged IDs to the frozen claim bindings and the cited December bank lines. These are candidate facts for private review. No new external permissions follow from a successful replay.

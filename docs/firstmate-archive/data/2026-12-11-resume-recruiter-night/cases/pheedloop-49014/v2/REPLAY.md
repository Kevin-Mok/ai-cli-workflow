# Replay the private PheedLoop v2 comparison

Check the local hashes, apply both diffs to scratch copies of v1 and compare the rebuilt files byte for byte. The draft stays on external hold even if all checks pass.

Use fish in `/home/kevin/coding/firstmate/data/2026-12-11-resume-recruiter-night/cases/pheedloop-49014/v2` without sudo. Keep the scratch directory private. Stop at the first error. The recorded tools were pdfTeX 1.40.25, Poppler 24.02.0 and v22.15.0 with the pinned portfolio layout reference. Use a temporary directory under v2 for scratch. The recorded run used an isolated temporary directory there and removed its own scratch files.

## Check the frozen files

sha256sum --check --quiet SHA256SUMS

Expect no output and exit 0. This manifest includes the v2 proof, source and render, the two v1 inputs for patching, the v1 PDF and map, the frozen listing and the source and layout references. The prior manifest is preserved. The live run prompt is excluded because it was extended. See `inputs.json` for its original hash and matching prefix length.

## Reconstruct and compare

set -lx TMPDIR "$PWD"

umask 077

set scratch (mktemp -d "$TMPDIR/replay.XXXXXXXX")

cp ../v1/resume.tex "$scratch/resume.tex"

env TMPDIR="$scratch" patch --batch --fuzz=0 "$scratch/resume.tex" < delta.diff

cmp "$scratch/resume.tex" resume.tex

env -C "$scratch" TMPDIR="$scratch" TEXMFVAR="$scratch/.texmf-var" TEXMFCONFIG="$scratch/.texmf-config" SOURCE_DATE_EPOCH=1797034909 FORCE_SOURCE_DATE=1 TZ=UTC pdflatex -no-shell-escape -interaction=nonstopmode -halt-on-error -file-line-error -jobname=resume '\pdftrailerid{}\input{resume.tex}' > "$scratch/pass1.txt"

env -C "$scratch" TMPDIR="$scratch" TEXMFVAR="$scratch/.texmf-var" TEXMFCONFIG="$scratch/.texmf-config" SOURCE_DATE_EPOCH=1797034909 FORCE_SOURCE_DATE=1 TZ=UTC pdflatex -no-shell-escape -interaction=nonstopmode -halt-on-error -file-line-error -jobname=resume '\pdftrailerid{}\input{resume.tex}' > "$scratch/pass2.txt"

cmp "$scratch/resume.pdf" resume.pdf

pdfinfo "$scratch/resume.pdf" | grep -E '^(Pages|Page size|Form|JavaScript):'

env TMPDIR="$scratch" python3 -B ../../../job-search-night/scripts/check-resume-layout.py --portfolio-root /home/kevin/coding/portfolio-site "$scratch/resume.pdf"

pdftotext -layout "$scratch/resume.pdf" "$scratch/resume-text.txt"

cmp "$scratch/resume-text.txt" resume-text.txt

pdftoppm -singlefile -f 1 -l 1 -r 200 -png "$scratch/resume.pdf" "$scratch/resume-preview"

cmp "$scratch/resume-preview.png" resume-preview.png

sha256sum "$scratch/resume.pdf" "$scratch/resume-preview.png" "$scratch/resume-text.txt"

cp ../v1/resume-text.txt "$scratch/from-v1.txt"

env TMPDIR="$scratch" patch --batch --fuzz=0 "$scratch/from-v1.txt" < text.diff

cmp "$scratch/from-v1.txt" resume-text.txt

The two patch calls should name only the scratch copies and report no offsets or fuzz. All five comparisons should exit 0 without output. The fixed timestamp and empty PDF trailer ID keep the local build reproducible. The expected layout output is below.

MS layout: top 48.95 pt; bottom 41.02 pt (5.18%); Web Dev target 33.72 pt, acceptable 21.79 to 51.72 pt.

## Inspect the result

Inspect the page at Letter size and compare the preview with the PDF. The headline is line 2 in the extracted text. The first two bullets occupy lines 7–8 and 12–13. They must fit above 264 pt and appear under Experience and Selected Projects respectively. The measured lower edges were 176.08 and 251.98 pt. Check 12 distinct bullets in the order in `approved-claims.json`. Match each sentence to its source line, evidence row and cited contribution. Collapse extraction whitespace and normalize the curly apostrophe in “blog’s” only for the wording check.

For external use, keep the Triway label and lines 20–23 on hold. A local text match does not confer permission. Charlie must review the exact new head and artifact hashes separately.

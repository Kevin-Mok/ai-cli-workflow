# Replay the Harbor draft offline

Verify the checksums, apply the recorded change to a private copy of the Greenhouse packet's LaTeX source, then compare the PDF, plain text and preview with v1. No files in the old packet need to change.

Use fish in `/home/kevin/coding/firstmate/data/2026-12-11-resume-recruiter-night/cases/harbor-5238900007` without sudo. Stop on any error. The private scratch directory remains under this case. The recorded tools are pdfTeX 1.40.25 (TeX Live 2023/Debian), Poppler 24.02.0 and Node v22.15.0. Use the pinned portfolio layout reference.

## 1. Verify all 53 inputs and artifacts

sha256sum --check --quiet SHA256SUMS

Expect silent success. The manifest includes all 15 original packet files, including TeX's empty auxiliary output, both bank namespaces, the approved evidence and local review artifacts.

## 2. Recreate v1 using the baseline


umask 077

set scratch (mktemp -d "$PWD/replay.XXXXXXXX")

cp /home/kevin/coding/firstmate/data/2026-12-10-budgeted-night/artifacts/harbor--5238900007/resume.tex "$scratch/resume.tex"

env TMPDIR="$scratch" patch --batch --fuzz=0 "$scratch/resume.tex" < delta.diff

cmp "$scratch/resume.tex" v1/resume.tex

env -C "$scratch" TMPDIR="$scratch" TEXMFVAR="$scratch/.texmf-var" TEXMFCONFIG="$scratch/.texmf-config" SOURCE_DATE_EPOCH=1797034395 FORCE_SOURCE_DATE=1 TZ=UTC pdflatex -no-shell-escape -interaction=nonstopmode -halt-on-error -file-line-error -jobname=resume '\pdftrailerid{}\input{resume.tex}' > "$scratch/pass1.txt"

env -C "$scratch" TMPDIR="$scratch" TEXMFVAR="$scratch/.texmf-var" TEXMFCONFIG="$scratch/.texmf-config" SOURCE_DATE_EPOCH=1797034395 FORCE_SOURCE_DATE=1 TZ=UTC pdflatex -no-shell-escape -interaction=nonstopmode -halt-on-error -file-line-error -jobname=resume '\pdftrailerid{}\input{resume.tex}' > "$scratch/pass2.txt"

cmp "$scratch/resume.pdf" v1/resume.pdf

The patch names a private copy. Both source and PDF comparisons should succeed silently. The two LaTeX passes disable shell escape and use the same timestamp as the saved build.

## 3. Check the page, text and image


pdfinfo "$scratch/resume.pdf" | grep -E '^(Pages|Page size|Form|JavaScript):'

env TMPDIR="$scratch" python3 -B ../../job-search-night/scripts/check-resume-layout.py --portfolio-root /home/kevin/coding/portfolio-site "$scratch/resume.pdf"

pdftotext -layout "$scratch/resume.pdf" "$scratch/resume-text.txt"

cmp "$scratch/resume-text.txt" v1/resume-text.txt

pdftoppm -singlefile -f 1 -l 1 -r 200 -png "$scratch/resume.pdf" "$scratch/resume-preview"

cmp "$scratch/resume-preview.png" v1/resume-preview.png

sha256sum "$scratch/resume.pdf" "$scratch/resume-preview.png" "$scratch/resume-text.txt"

Expect one 612 × 792 pt Letter page, no form or JavaScript, and 48.95 pt above and 35.77 pt below the text. The comparisons should exit 0. Verify the resulting SHA-256 values against these three records.

| Artifact | SHA-256 |
|---|---|
| PDF | `8d322940c62382ab9241f1f707c15c288dedf6602811c140d122679de8c6b7f2` |
| 200 DPI PNG | `3268b63f943b34ba2018a3ae9ebb68c69a62a6863d6f43b0fd5f39ab911ad216` |
| Layout text | `a72875b3e1a9ccaa56926fa09e3f7e9c8d607c1bac6dcb976f8fde75e210b5f8` |

## Evidence review

Compare lines 15–18, 28, 36–40, 42–54 and 63 of the frozen description with `requirements.json`. Follow each ID in `approved-claims.json` to the baseline bindings and the exact December bank line, wording, commit and file. R082-Y05 is the clean-checkout integration test. R082-B05 describes browser synchronization. The suffix alone is insufficient. The four exact crosswalk matches are R079-Y02, R079-Y03, R111-Y02 and R111-Y04.

Ensure the project title starts on a new line and stays above the freelance heading, with no duplicate project block. Match all 12 statements in order for each version. Join only the inherited line-end splits in “retaining” and “output” for wording comparisons. Keep the raw extractions intact. The checks do not establish live availability, employer clearance, or recruiter preference.

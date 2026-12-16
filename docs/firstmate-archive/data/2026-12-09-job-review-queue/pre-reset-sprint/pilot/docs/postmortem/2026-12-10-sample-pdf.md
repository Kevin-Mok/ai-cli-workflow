# Sample PDF smoke failure

The positive synthetic PDF check returned “missing selectable resume text.” The worksheet rejected the sample. No real PDF, user timing or application was affected. Inspect the generated text geometry and rerun the same check after a fixture-only change.

Lookup “PDF selectable text clipped synthetic Poppler fixture” returned a text-search highlighting case unrelated to PDF geometry. Direct stdin replay showed Poppler extracted 19 of 24 sample words. The fixture put every word on one line at a size that extended beyond the Letter media box. Shortening the synthetic words lets all 24 fit while preserving the acceptance threshold. The full smoke passed, including the positive PDF and missing-proof paths. Existing evidence, product code and readiness rules were unchanged. This lane-local fixture correction has no general finding to publish. The sprint prohibits writes to the original knowledge repository.

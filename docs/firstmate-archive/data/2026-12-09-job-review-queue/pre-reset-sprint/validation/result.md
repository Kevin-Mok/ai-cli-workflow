# Affirm posting identity

Public GETs on December 10, 2026 at 16:41 UTC distinguished the retired job from an exact live listing. This is point-in-time public posting evidence. All cases are validation controls. Discovery credit is zero.

| Posting | Public detail | Employer board API | Finding |
| --- | --- | --- | --- |
| 8181185003 | 302 to the generic Affirm board, which returned 200 | Exact ID returned 404 with “Job not found”. ID absent from all 224 board entries. | Retired on this board. |
| 8222698003 | 200 at exact Canadian posting | Exact detail and board entry agree on ID, URL, title and Remote Canada location. | Open at capture, Software Engineer I, Backend. |
| 8222697003 | 200 at distinct US posting | Same title and requisition code as the Canadian job, different ID and Remote US location. | Wrong identity for the Canadian job. |

Affirm's public careers page loads a jobs script that specifies Greenhouse's public board API and the board token `affirm`. The Canadian and US records share requisition `P-BE-L4-NA-27`. Use the employer board and posting ID to distinguish them. A generic board can return HTTP 200 and contain many live job links after the requested posting has retired.

## Evidence and replay

- The employer-to-board link is visible in the jobs script loaded by Affirm Careers. It names the API base, board token and jobs path. [Affirm Careers](https://www.affirm.com/careers) · [Affirm jobs script](https://www.affirm.com/sections-Jobs-65cbf014b3c569923b18.js) · [Public board inventory](https://boards-api.greenhouse.io/v1/boards/affirm/jobs)
- The retired replay requires the exact redirect, its destination headed “Current openings at Affirm”, the exact API error and absence from a complete inventory. Closure time, previous title and hiring outcome remain unknown. [Retired detail](https://job-boards.greenhouse.io/affirm/jobs/8181185003) · [Retired API record](https://boards-api.greenhouse.io/v1/boards/affirm/jobs/8181185003)
- The live replay requires the exact HTTPS response URL, the page's canonical host and path, HTTPS Open Graph URL, heading and location, and matching board plus detail API records. Greenhouse served an HTTP-scheme canonical inside the HTTPS page. The checker compares that metadata locally. [Canadian listing](https://job-boards.greenhouse.io/affirm/jobs/8222698003) · [Canadian API record](https://boards-api.greenhouse.io/v1/boards/affirm/jobs/8222698003) · [US sibling](https://job-boards.greenhouse.io/affirm/jobs/8222697003)

Run these from the validation directory with Python 3, without sudo. Each command reads local fixtures and verifies their SHA-256 hashes. The replay makes zero network requests.

| Command | Observed verdict | Exit |
| --- | --- | --- |
| `python3 -B replay.py --plain retired` | RETIRED | 0 |
| `python3 -B replay.py --plain canada` | OPEN | 0 |
| `python3 -B replay.py --plain wrong-country` | HOLD | 2 |

All 12 tests passed, including a same-URL body swap, an incomplete inventory, contradictory records, and blocked or rate-limited responses. The HTTP 401, 403, 429 and 503 cases are simulated. All three job URLs and their response bodies are real captures. The wrong-country replay deliberately pairs the Canadian target with the captured US page. For a later current-status decision, repeat the public GETs listed in the receipts and collect a new evidence set.

[Checker](replay.py) · [Tests](test_replay.py) · [Observed CLI outputs](proof/replay-output.txt) · [Test output](proof/test-output.txt) · [Body and receipt hashes](proof/SHA256SUMS)

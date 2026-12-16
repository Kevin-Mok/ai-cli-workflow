Captain, run these checks from the `konrad` working directory. No sudo required.

pdfinfo konrad-resume.pdf | awk '/^Pages:/ {print $2}'

**Expected**
```text
1
```

jq -r '.observed | [.postingId,.city,.workModelMarker] | join(" / ")' proof/posting.json

**Expected**
```text
5893240003 / Toronto / #LI-Hybrid
```

jq -r '[.packetElapsedMinutes,.baselineElapsedMinutes] | @csv' proof/timing.json

**Expected**
```text
4.95,0.28
```

**Verified.** Konrad lists a full-time Toronto hybrid role. Kevin’s 2024 U of T CS degree meets the education requirement. The posting gives no graduation-year cutoff or minimum full-time tenure. **Hold pending confirmation** of Toronto office availability and Canadian work authorization without sponsorship now or in the future. [Official posting](https://www.konrad.com/careers/job/software-developer-entry-level_5893240003)

**Use.** Review the [one-page résumé](./konrad-resume.pdf) beside the [scorecard](./scorecard.md). The course prototype and mobile tracker have verified supporting evidence but still need Kevin’s approval for employer disclosure.

**Implemented.** The tailored draft directly supports **4 of 7 qualifications**, up from **3 of 7** in the existing résumé. The gain is concrete evidence of web fundamentals, from browser events and HTTP responses to HTTPS proxying. The verified packet took **4 min 57 s**, including a **17 s** model-assisted screening pass. No independent human preparation time was measured, so time savings remain unknown. [Result and timing details](./result.md)
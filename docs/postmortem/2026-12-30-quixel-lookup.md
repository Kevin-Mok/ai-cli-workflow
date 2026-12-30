# Quixel catalog lookup and admission

The first catalog read stopped at `r.content is not iterable`. Searching for `r.content is not iterable web.run` found no applicable remedy. The response was a plain string. Reading it directly verified the seller and five individual listings, including Old Stone Well and Firewood. Inspect the response type before parsing catalog results.

The rule admission pushed the index to 20,177 bytes. Six tests failed against the 20,000-byte cap in `tests/test_skill_admissions.py`. A search for `skill admissions 20000` found no specific remedy. Moving the full record to the linked admission notes left the index at 19,992 bytes. Two checks then identified the stale rule text and cost. Updating the exact assertion and measuring the 232-byte rule in the structured ledger restored all seven tests.

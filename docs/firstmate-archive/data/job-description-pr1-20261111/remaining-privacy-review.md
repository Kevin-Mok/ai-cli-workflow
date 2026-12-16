# Remaining PR1 privacy review — PRIVATE

This report supports owner review of the unapproved findings. It grants no approval.
Exact matched values are deliberately included here only; never stage or publish this file.
Two specifically approved fixture-email occurrences are excluded.

Current tree: d7b819cea1b75708c1b493e8a32a912d11fd869d
Delivered baseline tree: ddf81aa20729a7345ff7e389ce52d7083d497eb1
Unchanged gate: blocked, exit 1; 23 findings before the narrow approval.
Remaining: 21 file/category groups, 42 saved match records.
No scanner, central manifest, hooks, rules, source or index changed for this review.

Interpretation:
- Blob equality proves unchanged bytes, not that a finding is safe or approved.
- Baseline value equality proves prior presence, not a waiver.
- Synthetic/public provenance below is source-context evidence, not live verification.
- Values are exact JSON-quoted strings, one per line. Context excerpts may be clipped.

## 1. docs/linkedin-workflow.md
Category: email
Current blob: 238816847469542450e9224c12053c4f49874976
Baseline blob: 52d1b95998402e7d4bfc98af05468fe9e25da537
Blob comparison: CHANGED

Current line: 83 | category: email
Exact value: "alex@example.test"
Baseline: same exact value/category in same file; baseline line(s): 65.
Provenance evidence: Reserved example-domain address in checked-in synthetic
test/demo/documentation input; not a real candidate contact. Baseline presence is recorded
separately above.
Source excerpt: …VATE_JSON`. Private candidate JSON is `{ "name": "Alex Example", "email":
"alex@example.test" }` for the synthetic example. Approved evidence is an array of `{ "id":
"synthetic-python", "claim": "Built **Python** validat…
Owner disposition: UNAPPROVED / unchanged check remains binding.

Current line: 111 | category: email
Exact value: "<EMAIL>"
Baseline: same exact value/category in same file; baseline line(s): 93.
Provenance evidence: Checked-in workflow documentation/example. Source excerpt and delivered
baseline supply provenance; no blanket public/synthetic approval is inferred.
Source excerpt: …-in synthetic LinkedIn fixture. Only exact <EMAIL>` and
<EMAIL>` senders are currently accepted. HTTPS LinkedIn posting URLs are
canonicalized, including numeric IDs and removal…
Owner disposition: UNAPPROVED / unchanged check remains binding.

Current line: 111 | category: email
Exact value: "<EMAIL>"
Baseline: same exact value/category in same file; baseline line(s): 93.
Provenance evidence: Checked-in workflow documentation/example. Source excerpt and delivered
baseline supply provenance; no blanket public/synthetic approval is inferred.
Source excerpt: …arated by `---`. See the checked-in synthetic LinkedIn fixture. Only exact
<EMAIL>` and <EMAIL>` senders are currently accepted.
HTTPS LinkedIn posting URLs are canonicalized, i…
Owner disposition: UNAPPROVED / unchanged check remains binding.

## 2. fixtures/email/indeed-alert-2026-03-12.json
Category: email
Current blob: 13bb2472353de1a0a4bef74a7c7292d7b73da4f6
Baseline blob: 13bb2472353de1a0a4bef74a7c7292d7b73da4f6
Blob comparison: UNCHANGED

Current line: 5 | category: email
Exact value: "<EMAIL>"
Baseline: same exact value/category in same file; baseline line(s): 5.
Provenance evidence: Checked-in test/fixture literal. The surrounding synthetic/mock source
context is evidence for review; no real-account credential, provider-authentication or
public-identity approval is inferred.
Source excerpt: "from": "<EMAIL>",
Owner disposition: UNAPPROVED / unchanged check remains binding.

## 3. fixtures/email/indeed-alert-2026-03-13.json
Category: email
Current blob: 4cea5097da14121082e812065e7b5384b0d9b192
Baseline blob: 4cea5097da14121082e812065e7b5384b0d9b192
Blob comparison: UNCHANGED

Current line: 5 | category: email
Exact value: "<EMAIL>"
Baseline: same exact value/category in same file; baseline line(s): 5.
Provenance evidence: Checked-in test/fixture literal. The surrounding synthetic/mock source
context is evidence for review; no real-account credential, provider-authentication or
public-identity approval is inferred.
Source excerpt: "from": "<EMAIL>",
Owner disposition: UNAPPROVED / unchanged check remains binding.

## 4. fixtures/email/linkedin-alert-2026-03-12.json
Category: email
Current blob: 6dcef5f8e234c7a6886d564b5ba9feb7aff91117
Baseline blob: 6dcef5f8e234c7a6886d564b5ba9feb7aff91117
Blob comparison: UNCHANGED

Current line: 5 | category: email
Exact value: "<EMAIL>"
Baseline: same exact value/category in same file; baseline line(s): 5.
Provenance evidence: Checked-in test/fixture literal. The surrounding synthetic/mock source
context is evidence for review; no real-account credential, provider-authentication or
public-identity approval is inferred.
Source excerpt: "from": "<EMAIL>",
Owner disposition: UNAPPROVED / unchanged check remains binding.

## 5. fixtures/resume/representative-candidate.json
Category: email
Current blob: 95e96920ee9cbe14c8e9b453106f32a4e68fa2c1
Baseline blob: 95e96920ee9cbe14c8e9b453106f32a4e68fa2c1
Blob comparison: UNCHANGED

Current line: 3 | category: email
Exact value: "alex@example.test"
Baseline: same exact value/category in same file; baseline line(s): 3.
Provenance evidence: Reserved example-domain address in checked-in synthetic
test/demo/documentation input; not a real candidate contact. Baseline presence is recorded
separately above.
Source excerpt: "email": "alex@example.test",
Owner disposition: UNAPPROVED / unchanged check remains binding.

## 6. scripts/linkedin-demo.mjs
Category: email
Current blob: 205884e0938ca6d0c0921df54b3d2ec1f52b18a6
Baseline blob: 3a9578dbcc47ee4f11dc360ca31534bd60986b87
Blob comparison: CHANGED

Current line: 46 | category: email
Exact value: "alex@example.test"
Baseline: same exact value/category in same file; baseline line(s): 46.
Provenance evidence: Reserved example-domain address in checked-in synthetic
test/demo/documentation input; not a real candidate contact. Baseline presence is recorded
separately above.
Source excerpt: const defaultCandidate = { name: "Alex Example", email: "alex@example.test" };
Owner disposition: UNAPPROVED / unchanged check remains binding.

## 7. src/core/gmail-linkedin.ts
Category: email
Current blob: 3d82936cfb734770aea0898a1eef348947f0fe5f
Baseline blob: 3d82936cfb734770aea0898a1eef348947f0fe5f
Blob comparison: UNCHANGED

Current line: 21 | category: email
Exact value: "<EMAIL>"
Baseline: same exact value/category in same file; baseline line(s): 21.
Provenance evidence: Source-level sender admission literal in the existing LinkedIn email
parser/route. This is an allowlist constant, not a captured personal email or proof of sender
authentication.
Source excerpt: const SENDERS = new Set(["<EMAIL>",
"<EMAIL>"]);
Owner disposition: UNAPPROVED / unchanged check remains binding.

Current line: 21 | category: email
Exact value: "<EMAIL>"
Baseline: same exact value/category in same file; baseline line(s): 21.
Provenance evidence: Source-level sender admission literal in the existing LinkedIn email
parser/route. This is an allowlist constant, not a captured personal email or proof of sender
authentication.
Source excerpt: const SENDERS = new Set(["<EMAIL>",
"<EMAIL>"]);
Owner disposition: UNAPPROVED / unchanged check remains binding.

## 8. src/core/linkedin-route.ts
Category: email
Current blob: efa7eb1a536bbe52cabc93a743aa6c43d282afca
Baseline blob: efa7eb1a536bbe52cabc93a743aa6c43d282afca
Blob comparison: UNCHANGED

Current line: 16 | category: email
Exact value: "<EMAIL>"
Baseline: same exact value/category in same file; baseline line(s): 16.
Provenance evidence: Source-level sender admission literal in the existing LinkedIn email
parser/route. This is an allowlist constant, not a captured personal email or proof of sender
authentication.
Source excerpt: if (!["<EMAIL>",
"<EMAIL>"].includes(sender)) throw new Error("LinkedIn sender is not
allowlisted; hold for review.");
Owner disposition: UNAPPROVED / unchanged check remains binding.

Current line: 16 | category: email
Exact value: "<EMAIL>"
Baseline: same exact value/category in same file; baseline line(s): 16.
Provenance evidence: Source-level sender admission literal in the existing LinkedIn email
parser/route. This is an allowlist constant, not a captured personal email or proof of sender
authentication.
Source excerpt: if (!["<EMAIL>",
"<EMAIL>"].includes(sender)) throw new Error("LinkedIn sender is not
allowlisted; hold for review.");
Owner disposition: UNAPPROVED / unchanged check remains binding.

## 9. tests/codex-resume-dispatch.test.ts
Category: email
Current blob: 0ea8bc7fe592fb74768a01b3b795a5c82dc1e775
Baseline blob: 405e4e33e5076c79ed39cdbe2ab075e40a4d6baf
Blob comparison: CHANGED

Current line: 24 | category: email
Exact value: "synthetic@example.test"
Baseline: same exact value/category in same file; baseline line(s): 22.
Provenance evidence: Reserved example-domain address in checked-in synthetic
test/demo/documentation input; not a real candidate contact. Baseline presence is recorded
separately above.
Source excerpt: …, transport, privateDir, candidate: { name: "Synthetic Candidate", email:
"synthetic@example.test" }, evidence: [{ id: "approved", claim: "Built a synthetic demo.",
source: "synthetic://approved", skills: [], approved: t…
Owner disposition: UNAPPROVED / unchanged check remains binding.

Current line: 96 | category: email
Exact value: "changed@example.test"
Baseline: same exact value/category in same file; baseline line(s): 94.
Provenance evidence: Reserved example-domain address in checked-in synthetic
test/demo/documentation input; not a real candidate contact. Baseline presence is recorded
separately above.
Source excerpt: prepared.candidate.email = "changed@example.test";
Owner disposition: UNAPPROVED / unchanged check remains binding.

## 10. tests/connection-cli.test.ts
Category: email
Current blob: f225ee67e23d00d570bd042c494d73a9b600f768
Baseline blob: 8718870a27b4c2c56a9ff803d2460c18a1bbbc25
Blob comparison: CHANGED

Current line: 51 | category: email
Exact value: "synthetic@example.test"
Baseline: same exact value/category in same file; baseline line(s): 46.
Provenance evidence: Reserved example-domain address in checked-in synthetic
test/demo/documentation input; not a real candidate contact. Baseline presence is recorded
separately above.
Source excerpt: const candidateFile = jsonFile("candidate.json", { name: "Synthetic Candidate",
email: "synthetic@example.test" });
Owner disposition: UNAPPROVED / unchanged check remains binding.

## 11. tests/gmail-linkedin.test.ts
Category: email
Current blob: 17cb5fcda1ecfd3ba2a3dd05bf6081514357245f
Baseline blob: 17cb5fcda1ecfd3ba2a3dd05bf6081514357245f
Blob comparison: UNCHANGED

Current line: 15 | category: email
Exact value: "<EMAIL>"
Baseline: same exact value/category in same file; baseline line(s): 15, 21, 37, 45, 62.
Provenance evidence: Checked-in test/fixture literal. The surrounding synthetic/mock source
context is evidence for review; no real-account credential, provider-authentication or
public-identity approval is inferred.
Source excerpt: { name: "From", value: 'LinkedIn Jobs <<EMAIL>>' },
Owner disposition: UNAPPROVED / unchanged check remains binding.

Current line: 21 | category: email
Exact value: "<EMAIL>"
Baseline: same exact value/category in same file; baseline line(s): 15, 21, 37, 45, 62.
Provenance evidence: Checked-in test/fixture literal. The surrounding synthetic/mock source
context is evidence for review; no real-account credential, provider-authentication or
public-identity approval is inferred.
Source excerpt: return { verifier: "local-gmail", messageId: "synthetic-gmail-01", sender:
"<EMAIL>", authenticated: true,
Owner disposition: UNAPPROVED / unchanged check remains binding.

Current line: 37 | category: email
Exact value: "<EMAIL>"
Baseline: same exact value/category in same file; baseline line(s): 15, 21, 37, 45, 62.
Provenance evidence: Checked-in test/fixture literal. The surrounding synthetic/mock source
context is evidence for review; no real-account credential, provider-authentication or
public-identity approval is inferred.
Source excerpt: expect(result.email.from).toBe("<EMAIL>");
Owner disposition: UNAPPROVED / unchanged check remains binding.

Current line: 44 | category: email
Exact value: "evil@linkedin.com.evil.test"
Baseline: same exact value/category in same file; baseline line(s): 44.
Provenance evidence: Checked-in test/fixture literal. The surrounding synthetic/mock source
context is evidence for review; no real-account credential, provider-authentication or
public-identity approval is inferred.
Source excerpt: expect(parseTrustedGmailLinkedIn(input, { ...trust(input), sender:
"evil@linkedin.com.evil.test" }).status).toBe("held");
Owner disposition: UNAPPROVED / unchanged check remains binding.

Current line: 45 | category: email
Exact value: "attacker@example.test"
Baseline: same exact value/category in same file; baseline line(s): 45.
Provenance evidence: Reserved example-domain address in checked-in synthetic
test/demo/documentation input; not a real candidate contact. Baseline presence is recorded
separately above.
Source excerpt: const forged = message(); forged.payload.headers[0].value =
"<EMAIL>, attacker@example.test";
Owner disposition: UNAPPROVED / unchanged check remains binding.

Current line: 45 | category: email
Exact value: "<EMAIL>"
Baseline: same exact value/category in same file; baseline line(s): 15, 21, 37, 45, 62.
Provenance evidence: Checked-in test/fixture literal. The surrounding synthetic/mock source
context is evidence for review; no real-account credential, provider-authentication or
public-identity approval is inferred.
Source excerpt: const forged = message(); forged.payload.headers[0].value =
"<EMAIL>, attacker@example.test";
Owner disposition: UNAPPROVED / unchanged check remains binding.

Current line: 62 | category: email
Exact value: "<EMAIL>"
Baseline: same exact value/category in same file; baseline line(s): 15, 21, 37, 45, 62.
Provenance evidence: Checked-in test/fixture literal. The surrounding synthetic/mock source
context is evidence for review; no real-account credential, provider-authentication or
public-identity approval is inferred.
Source excerpt: const raw = ['From: LinkedIn Jobs', ' <<EMAIL>>', 'Subject:
=?UTF-8?B?U3ludGhldGljIGFsZXJ0?=', 'MIME-Version: 1.0', 'Content-Type: multipart/alternative;
boundary="synthetic-boundary"', '', '--synthetic…
Owner disposition: UNAPPROVED / unchanged check remains binding.

## 12. tests/indeed-auth.test.ts
Category: credential
Current blob: 57b9c8e748148ca40d98c85e622b3991ebf18677
Baseline blob: 57b9c8e748148ca40d98c85e622b3991ebf18677
Blob comparison: UNCHANGED

Current line: 56 | category: credential
Exact value: "<CREDENTIAL>"
Baseline: same exact value/category in same file; baseline line(s): 56, 101.
Provenance evidence: Checked-in test/fixture literal. The surrounding synthetic/mock source
context is evidence for review; no real-account credential, provider-authentication or
public-identity approval is inferred.
Source excerpt: password: "<CREDENTIAL>"
Owner disposition: UNAPPROVED / unchanged check remains binding.

Current line: 101 | category: credential
Exact value: "<CREDENTIAL>"
Baseline: same exact value/category in same file; baseline line(s): 56, 101.
Provenance evidence: Checked-in test/fixture literal. The surrounding synthetic/mock source
context is evidence for review; no real-account credential, provider-authentication or
public-identity approval is inferred.
Source excerpt: password: "<CREDENTIAL>",
Owner disposition: UNAPPROVED / unchanged check remains binding.

## 13. tests/job-resume.test.ts
Category: email
Current blob: 13d37c4cbc88592d3632110e3b5036d4099a91a8
Baseline blob: 13d37c4cbc88592d3632110e3b5036d4099a91a8
Blob comparison: UNCHANGED

Current line: 11 | category: email
Exact value: "alex@example.test"
Baseline: same exact value/category in same file; baseline line(s): 11.
Provenance evidence: Reserved example-domain address in checked-in synthetic
test/demo/documentation input; not a real candidate contact. Baseline presence is recorded
separately above.
Source excerpt: candidate: { name: "Alex Example", email: "alex@example.test" },
Owner disposition: UNAPPROVED / unchanged check remains binding.

## 14. tests/job-workflow-admission.test.ts
Category: email
Current blob: 4c79098faabdca829d7b620be32c72642e965c97
Baseline blob: 6e600c1e41aa4fcaa44274d069a981bd423c6a9d
Blob comparison: CHANGED

Current line: 20 | category: email
Exact value: "synthetic@example.test"
Baseline: same exact value/category in same file; baseline line(s): 19.
Provenance evidence: Reserved example-domain address in checked-in synthetic
test/demo/documentation input; not a real candidate contact. Baseline presence is recorded
separately above.
Source excerpt: const candidate = { name: "Synthetic Candidate", email: "synthetic@example.test"
};
Owner disposition: UNAPPROVED / unchanged check remains binding.

Current line: 42 | category: email
Exact value: "<EMAIL>"
Baseline: same exact value/category in same file; baseline line(s): 41.
Provenance evidence: Checked-in test/fixture literal. The surrounding synthetic/mock source
context is evidence for review; no real-account credential, provider-authentication or
public-identity approval is inferred.
Source excerpt: from: "<EMAIL>", subject: "Synthetic jobs",
Owner disposition: UNAPPROVED / unchanged check remains binding.

## 15. tests/job-workflow.test.ts
Category: email
Current blob: eda1763a76d0f023b2948f4f2eaeeeb16c35a132
Baseline blob: a5a7b802c854f0fb9f715fc77bbfc27f3ceaa6b8
Blob comparison: CHANGED

Current line: 17 | category: email
Exact value: "synthetic@example.test"
Baseline: same exact value/category in same file; baseline line(s): 16.
Provenance evidence: Reserved example-domain address in checked-in synthetic
test/demo/documentation input; not a real candidate contact. Baseline presence is recorded
separately above.
Source excerpt: const candidate = { name: "Synthetic Candidate", email: "synthetic@example.test"
};
Owner disposition: UNAPPROVED / unchanged check remains binding.

Current line: 104 | category: email
Exact value: "updated@example.test"
Baseline: same exact value/category in same file; baseline line(s): 100.
Provenance evidence: Reserved example-domain address in checked-in synthetic
test/demo/documentation input; not a real candidate contact. Baseline presence is recorded
separately above.
Source excerpt: { evidence, candidate: { ...candidate, email: "updated@example.test" } }
Owner disposition: UNAPPROVED / unchanged check remains binding.

Current line: 148 | category: email
Exact value: "changed@example.test"
Baseline: same exact value/category in same file; baseline line(s): 143, 284.
Provenance evidence: Reserved example-domain address in checked-in synthetic
test/demo/documentation input; not a real candidate contact. Baseline presence is recorded
separately above.
Source excerpt: const [blocked] = await processLinkedInWork({ store, transport, privateDir,
evidence, candidate: { ...candidate, email: "changed@example.test" } });
Owner disposition: UNAPPROVED / unchanged check remains binding.

Current line: 295 | category: email
Exact value: "changed@example.test"
Baseline: same exact value/category in same file; baseline line(s): 143, 284.
Provenance evidence: Reserved example-domain address in checked-in synthetic
test/demo/documentation input; not a real candidate contact. Baseline presence is recorded
separately above.
Source excerpt: if (mutation === "candidate") changed.candidate.email = "changed@example.test";
Owner disposition: UNAPPROVED / unchanged check remains binding.

## 16. tests/linkedin-demo-inputs.test.ts
Category: email
Current blob: 4620332d179829b9337a33247bbffaf523e4f96c
Baseline blob: 4620332d179829b9337a33247bbffaf523e4f96c
Blob comparison: UNCHANGED

Current line: 17 | category: email
Exact value: "jordan@example.test"
Baseline: same exact value/category in same file; baseline line(s): 17, 43.
Provenance evidence: Reserved example-domain address in checked-in synthetic
test/demo/documentation input; not a real candidate contact. Baseline presence is recorded
separately above.
Source excerpt: fs.writeFileSync(candidate, JSON.stringify({ name: "Jordan Example", email:
"jordan@example.test" }));
Owner disposition: UNAPPROVED / unchanged check remains binding.

Current line: 43 | category: email
Exact value: "jordan@example.test"
Baseline: same exact value/category in same file; baseline line(s): 17, 43.
Provenance evidence: Reserved example-domain address in checked-in synthetic
test/demo/documentation input; not a real candidate contact. Baseline presence is recorded
separately above.
Source excerpt: expect(snapshot).toMatchObject({ name: "Jordan Example", email:
"jordan@example.test" });
Owner disposition: UNAPPROVED / unchanged check remains binding.

Current line: 56 | category: email
Exact value: "different@example.test"
Baseline: same exact value/category in same file; baseline line(s): 56.
Provenance evidence: Reserved example-domain address in checked-in synthetic
test/demo/documentation input; not a real candidate contact. Baseline presence is recorded
separately above.
Source excerpt: fs.writeFileSync(s.candidate, JSON.stringify({ name: "Different Example", email:
"different@example.test" }));
Owner disposition: UNAPPROVED / unchanged check remains binding.

## 17. tests/linkedin-eligibility-version.test.ts
Category: email
Current blob: 558ddb3e76a156ba0c7e60da6bf3a132f05afc32
Baseline blob: 979248aa0485805f0e69ac9d5d6876d9eff8af18
Blob comparison: CHANGED

Current line: 18 | category: email
Exact value: "synthetic@example.test"
Baseline: same exact value/category in same file; baseline line(s): 17.
Provenance evidence: Reserved example-domain address in checked-in synthetic
test/demo/documentation input; not a real candidate contact. Baseline presence is recorded
separately above.
Source excerpt: const candidate = { name: "Synthetic Candidate", email: "synthetic@example.test"
};
Owner disposition: UNAPPROVED / unchanged check remains binding.

## 18. tests/linkedin-read-retries.test.ts
Category: email
Current blob: 5da77dce8e8c47b51d6c85df6956a4dbc739f9d6
Baseline blob: c8b4596badcfca7d699c550b512b682d786cefc5
Blob comparison: CHANGED

Current line: 22 | category: email
Exact value: "synthetic@example.test"
Baseline: same exact value/category in same file; baseline line(s): 21.
Provenance evidence: Reserved example-domain address in checked-in synthetic
test/demo/documentation input; not a real candidate contact. Baseline presence is recorded
separately above.
Source excerpt: const candidate = { name: "Synthetic Candidate", email: "synthetic@example.test"
};
Owner disposition: UNAPPROVED / unchanged check remains binding.

Current line: 51 | category: email
Exact value: "<EMAIL>"
Baseline: same exact value/category in same file; baseline line(s): 50.
Provenance evidence: Checked-in test/fixture literal. The surrounding synthetic/mock source
context is evidence for review; no real-account credential, provider-authentication or
public-identity approval is inferred.
Source excerpt: from: "<EMAIL>", subject: "Synthetic job",
Owner disposition: UNAPPROVED / unchanged check remains binding.

## 19. tests/linkedin-route.test.ts
Category: email
Current blob: 5601c59ffd1e114d9f93a1831ec52bc6df97aa59
Baseline blob: 5601c59ffd1e114d9f93a1831ec52bc6df97aa59
Blob comparison: UNCHANGED

Current line: 225 | category: email
Exact value: "attacker@linkedin.com.evil.test"
Baseline: same exact value/category in same file; baseline line(s): 225.
Provenance evidence: Checked-in test/fixture literal. The surrounding synthetic/mock source
context is evidence for review; no real-account credential, provider-authentication or
public-identity approval is inferred.
Source excerpt: expect(() => ingestLinkedInEmail(store, { ...email, from:
"attacker@linkedin.com.evil.test" }, { fixture: true })).toThrow(/sender/i);
Owner disposition: UNAPPROVED / unchanged check remains binding.

## 20. tests/resume-layout.test.ts
Category: email
Current blob: c96a4dc393e0cadf8d34c2221e45e6783e99952b
Baseline blob: c96a4dc393e0cadf8d34c2221e45e6783e99952b
Blob comparison: UNCHANGED

Current line: 128 | category: email
Exact value: "alex@example.test"
Baseline: same exact value/category in same file; baseline line(s): 128.
Provenance evidence: Reserved example-domain address in checked-in synthetic
test/demo/documentation input; not a real candidate contact. Baseline presence is recorded
separately above.
Source excerpt: for (const url of ["mailto:alex@example.test", "https://example.test/studio",
"https://example.test/importer", "https://example.test/portal",
"https://example.test/in/alex-example", "https://example.test/alex-example"]) …
Owner disposition: UNAPPROVED / unchanged check remains binding.

## 21. tests/resume-profile.test.ts
Category: email
Current blob: 0227cbafddba7f31f74bcdae317a481f10877181
Baseline blob: 0227cbafddba7f31f74bcdae317a481f10877181
Blob comparison: UNCHANGED

Current line: 16 | category: email
Exact value: "alex@example.test"
Baseline: same exact value/category in same file; baseline line(s): 16, 43, 167.
Provenance evidence: Reserved example-domain address in checked-in synthetic
test/demo/documentation input; not a real candidate contact. Baseline presence is recorded
separately above.
Source excerpt: name: "Alex Example", email: "alex@example.test",
Owner disposition: UNAPPROVED / unchanged check remains binding.

Current line: 43 | category: email
Exact value: "alex@example.test"
Baseline: same exact value/category in same file; baseline line(s): 16, 43, 167.
Provenance evidence: Reserved example-domain address in checked-in synthetic
test/demo/documentation input; not a real candidate contact. Baseline presence is recorded
separately above.
Source excerpt: "http://example.test/profile", "HTTP://example.test/profile",
"ftp://example.test/profile", "javascript:alert(1)", "mailto:alex@example.test"
Owner disposition: UNAPPROVED / unchanged check remains binding.

Current line: 167 | category: email
Exact value: "alex@example.test"
Baseline: same exact value/category in same file; baseline line(s): 16, 43, 167.
Provenance evidence: Reserved example-domain address in checked-in synthetic
test/demo/documentation input; not a real candidate contact. Baseline presence is recorded
separately above.
Source excerpt: expect(html).toContain('href="mailto:alex@example.test"');
Owner disposition: UNAPPROVED / unchanged check remains binding.

## Remaining delivery state

No commit, no-mistakes run, push, PR, CI or PR2 started.
Staged snapshot and private patch are preserved. Prior 275-test/build evidence is unchanged.
Await owner instruction covering the remaining findings and a supported admission path.
Do not repeat the scanner, edit central policy, or extend the two-occurrence approval.

# Focused dispatch suite cannot import Pi TypeScript fixture

The full focused dispatch suite stopped after its native Codex and Pi Ultra launch cases passed because Node 22.15.0 rejected a TypeScript file in a subsequent existing Pi fixture.

- Symptom: `ERR_UNKNOWN_FILE_EXTENSION`, expected exit 0 but got 1.
- Evidence: `green.log`, suite exit 1 after 390504 ms.
- Impact: full focused regression is not yet green; native Codex Ultra defining case and canonical lint already passed.
- Status: investigating the existing fixture runtime without changing the frozen launcher scripts.
- Next steps: inspect the exact failing fixture and existing installed Node runtimes; reproduce the import under a compatible already-installed runtime before rerunning validation.
- Scope: no new packages or launch-script edits; cross-project tracked learning writes remain outside this worker's authority.

## Runtime diagnosis and retry

The failing existing test invokes plain `node --input-type=module` to import a generated `.pi-ext.ts` file.
The worker PATH selected Node 22.15.0, which requires opt-in type stripping.
A pre-existing Node 23.6.0 binary is installed under the existing fnm versions directory and enables direct TypeScript import.
Its version check and a minimal typed-module import both passed before retry.
The entire focused suite is rerunning with that existing runtime directory prepended only for this invocation; no package, global configuration, source or assertion was changed.
Lookup `ERR_UNKNOWN_FILE_EXTENSION TypeScript Node` found a headless tsx/IPC workaround, but it concerns a different failure and was not applied.
Full retry evidence is `green-node23.log`; completion is pending.

The complete Node 23.6.0 retry has passed the previously failing worker-registry TypeScript import cases and continues through the remaining original dispatch cases.

Final resolution: complete focused dispatch suite passed under existing Node 23.6.0 with exit 0 in 578601 ms, including the TypeScript registry cases and every remaining original test.
No production or test assertion change was needed for this environment mismatch.

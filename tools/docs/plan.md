# Plan

- [x] Implement and verify `try-models.py` according to [design.md](design.md).
  Verification results and usage: [architecture.md](architecture.md).
  Local Git checkpoint follows completion. No remaining steps.

- [x] Remove forced JSON mode and document readable capture to `tmp/output.md`.
  Verified syntax, model arguments, streaming, and failure handling with a mocked
  CLI; see [architecture.md](architecture.md). No remaining steps.

- [x] Preload llama.cpp models through HTTP, then limit each prompt run to five
  minutes; verify readiness, failures, timeout continuation, and readable output.
  Six focused tests passed; see [architecture.md](architecture.md). No remaining steps.

- [x] Fix preload authentication using pi's provider credentials; verify key
  selection, authenticated requests, and existing timeout behavior.
  All 11 focused tests passed; authenticated model listing returned HTTP 200
  from both servers. No remaining steps.

- [x] Format provider/model headings as Markdown H1 with a following blank line.
  Verified exact output in a mocked run; all 11 existing tests passed.

- [x] Unload timed-out llama.cpp models and verify server cleanup before
  continuing; stop the batch if cleanup cannot be confirmed.
  All 15 focused tests passed; live unload was not run. No remaining steps.

- [x] Report elapsed prompt time excluding model loading and cleanup.
  All 15 tests passed, including deterministic success/timeout timing checks.

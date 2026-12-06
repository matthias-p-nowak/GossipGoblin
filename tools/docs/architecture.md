# Model comparison runner

`try-models.py` uses only Python's standard library. `list_models()` parses the
installed CLI's table; `main()` validates the prompt file and launches each model
with an argument list, avoiding shell interpretation. Child stdout is inherited
and stderr is merged into it. See [design.md](design.md) for output and failure
behavior.

`load_model()` derives the base URL from `llama-server=URL` providers. It uses
standard-library `urllib` JSON requests to inspect `/models`, request
`/models/load` when needed, and poll once per second for readiness. A monotonic
30-minute loading deadline also bounds each HTTP request. `provider_api_key()`
reads the matching API-key credential from pi's `auth.json`, honoring the
directory, environment overrides, and key formats specified in
[design.md](design.md). Credential files are read only; errors omit key values.
The API contract is documented in the
[llama.cpp server reference](https://github.com/ggml-org/llama.cpp/blob/master/tools/server/README.md#post-modelsload-load-a-model).

Only after readiness does `main()` call `subprocess.run(timeout=300)` for the
prompt. Python kills and waits for that subprocess on timeout. `unload_model()`
then uses authenticated `POST /models/unload` and polls `/models` until the
matching model reports `unloaded`, within a separate monotonic 60-second budget.
`model_request()` shares authentication and JSON handling between loading and
unloading. The timeout footer remains 124; cleanup failure stops the batch with
an explicit message instead of launching another model. Successful runs leave
models loaded. Detached local tool processes are not explicitly stopped. Load
errors produce status 1 and skip that prompt. Providers without a llama-server
URL skip preloading and report remote timeout cleanup as unsupported.

The prompt call is bracketed by `time.monotonic()` readings. A `finally` block
prints elapsed seconds to two decimal places before timeout cleanup, including
failed or interrupted calls. Preload failures do not print prompt timing.

Usage from the repository root:

```bash
set -o pipefail
python3 tools/try-models.py tmp/next.md 2>&1 | tee tmp/output.md
```

The runner omits `--mode`, using pi's default readable text output alongside
Markdown H1 provider/model headings (with a trailing blank line) and exit
statuses. `pipefail` preserves a failing
runner's pipeline status. `tee` overwrites the output file on each invocation.

Verification: parsed 37 models from the installed `pi --list-models`; a temporary
fake CLI verified exact arguments (including a prompt path with spaces and shell
characters), heading order, streamed diagnostics, continuation after failure,
discovery failure, empty discovery, and missing prompt rejection. Live model
inference was not run.

Readable-output update: Python syntax and a mocked CLI verified the invocation
omits `--mode`, inherits stdout, merges stderr, continues after a failed model,
and returns a nonzero status if any model fails. Live inference was not run.

Preload/timeout verification: six tests pass with
`PYTHONDONTWRITEBYTECODE=1 python3 -m unittest discover -s tools -p 'test_try_models.py' -v`.
They cover HTTP load/readiness sequencing, already-ready and single-model
servers, load rejection/missing models, the independent loading budget,
non-llama providers, and prompt timeout/failure continuation with readable output.
HTTP and prompt calls are mocked; live loading/inference was not run.

Authentication fix verification: all 11 focused tests passed, including exact
provider selection, default/custom credential paths, override precedence,
stored environment references, missing/malformed stores, and Bearer headers on
load/status requests. Using the real stored credentials, read-only `GET /models`
returned HTTP 200 on both configured servers (8 and 29 models). No live model
loading or inference was run.

Heading-format verification: a mocked run confirmed the H1 and following blank
line; all 11 existing tests passed. Already-running captures retain their format.

Timeout cleanup verification: all 15 tests passed. New mocked HTTP checks cover
authenticated unload payloads, polling until confirmed unloading, rejected or
unverifiable cleanup, and the cleanup deadline. Runner checks verify unloading
before the next model and stopping after cleanup failure. No live unload or
inference was performed.

Elapsed-time verification: all 15 tests passed. Deterministic clock readings
verify success and timeout durations, no timing for skipped prompts, and timing
output before a cleanup failure. No live inference was run.

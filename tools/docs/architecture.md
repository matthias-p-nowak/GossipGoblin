# Model comparison runner

`try-models.py` uses only Python's standard library. `list_models()` parses the
installed CLI's table; `main()` validates the prompt file and launches each model
with an argument list, avoiding shell interpretation. Child stdout is inherited
and stderr is merged into it. See [design.md](design.md) for output and failure
behavior.

Usage from the repository root:

```bash
set -o pipefail
python3 tools/try-models.py tmp/next.md 2>&1 | tee tmp/output.md
```

The runner omits `--mode`, using pi's default readable text output alongside
provider/model headings and exit statuses. `pipefail` preserves a failing
runner's pipeline status. `tee` overwrites the output file on each invocation.

Verification: parsed 37 models from the installed `pi --list-models`; a temporary
fake CLI verified exact arguments (including a prompt path with spaces and shell
characters), heading order, streamed diagnostics, continuation after failure,
discovery failure, empty discovery, and missing prompt rejection. Live model
inference was not run.

Readable-output update: Python syntax and a mocked CLI verified the invocation
omits `--mode`, inherits stdout, merges stderr, continues after a failed model,
and returns a nonzero status if any model fails. Live inference was not run.

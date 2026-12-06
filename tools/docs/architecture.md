# Model comparison runner

`try-models.py` uses only Python's standard library. `list_models()` parses the
installed CLI's table; `main()` validates the prompt file and launches each model
with an argument list, avoiding shell interpretation. Child stdout is inherited
and stderr is merged into it. See [design.md](design.md) for output and failure
behavior.

Usage from this directory:

```bash
set -o pipefail
./try-models.py prompt.txt 2>&1 | tee model-results.txt
```

The capture includes text headings alongside pi's JSON events, so the combined
file is not pure JSON. `pipefail` preserves a failing runner's pipeline status.

Verification: parsed 37 models from the installed `pi --list-models`; a temporary
fake CLI verified exact arguments (including a prompt path with spaces and shell
characters), heading order, streamed diagnostics, continuation after failure,
discovery failure, empty discovery, and missing prompt rejection. Live model
inference was not run.

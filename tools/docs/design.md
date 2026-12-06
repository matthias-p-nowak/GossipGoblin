# Model comparison runner

`try-models.py PROMPT_FILE` discovers models using `pi --list-models` and
runs each provider/model pair sequentially with
`pi --provider PROVIDER --model MODEL -p @PROMPT_FILE`.
Use pi's default readable text output for capture in Markdown files.

Before each `llama-server=URL` model run, use llama.cpp's native
`POST /models/load` with the model ID and poll `GET /models` until its status
is `loaded`. Already loaded models need no load request. A single-model server
without router status is already ready. Loading has a separate 30-minute budget
and does not count toward the prompt timeout. HTTP Bearer authentication uses
`LLAMA_SERVER_API_KEY`, then the legacy `LLAMA_API_KEY` override, then the exact
provider's API key from pi's `auth.json`. The store is under
`PI_CODING_AGENT_DIR` when set, otherwise `~/.pi/agent/`. Missing credentials
allow anonymous requests. Keys are never printed. Stored literal keys and
`$VAR` / `${VAR}` references (credential `env` before process environment) are
supported; command-based keys fail with a message to use an environment override.

Each prompt subprocess has a 300-second wall-clock limit, including any tool
calls. Report `Prompt elapsed: N.NN seconds` after each attempted prompt,
using monotonic wall-clock time around the subprocess only, excluding preload
and remote cleanup. Skipped prompts have no elapsed-time line.
A timeout kills and reaps the subprocess, preserves streamed output,
and reports exit status 124. For llama-server providers, it then sends an
authenticated `POST /models/unload` for that model and polls `GET /models`
until the model reports `unloaded`. Cleanup has a separate 60-second budget;
rejection, missing router status, HTTP errors, or deadline expiry stop the batch
with an explicit cleanup failure. Continue only after confirmed unloading.
Other providers report that remote cleanup is unsupported and continue.
Load failures skip
that prompt, report exit status 1, and continue. Other providers skip explicit
preloading and still receive the prompt time limit.

Each run has a flushed Markdown H1 heading,
`# Provider: PROVIDER | Model: MODEL`, followed by a blank line, and an
exit-status footer.
Model output and diagnostics stream to stdout for capture with `tee`.
Failed runs allow later models to run unless timeout cleanup fails; the script exits nonzero
if any run fails. Invalid input, failed discovery, or an empty model list fails
before running models. Ctrl+C stops the runner.

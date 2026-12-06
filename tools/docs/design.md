# Model comparison runner

`try-models.py PROMPT_FILE` discovers models using `pi --list-models` and
runs each provider/model pair sequentially with
`pi --provider PROVIDER --model MODEL -p @PROMPT_FILE`.
Use pi's default readable text output for capture in Markdown files.

Before each `llama-server=URL` model run, use llama.cpp's native
`POST /models/load` with the model ID and poll `GET /models` until its status
is `loaded`. Already loaded models need no load request. A single-model server
without router status is already ready. Loading has a separate 30-minute budget
and does not count toward the prompt timeout. Optional `LLAMA_API_KEY` supplies
Bearer authentication for these HTTP requests.

Each prompt subprocess has a 300-second wall-clock limit, including any tool
calls. A timeout kills and reaps the subprocess, preserves streamed output,
reports exit status 124, and continues to the next model. Load failures skip
that prompt, report exit status 1, and continue. Other providers skip explicit
preloading and still receive the prompt time limit.

Each run has a flushed provider/model heading and an exit-status footer.
Model output and diagnostics stream to stdout for capture with `tee`.
Failed runs do not prevent later models from running; the script exits nonzero
if any run fails. Invalid input, failed discovery, or an empty model list fails
before running models. Ctrl+C stops the runner.

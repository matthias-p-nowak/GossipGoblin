# Model comparison runner

`try-models.py PROMPT_FILE` discovers models using `pi --list-models` and
runs each provider/model pair sequentially with
`pi --provider PROVIDER --model MODEL -p @PROMPT_FILE`.
Use pi's default readable text output for capture in Markdown files.

Each run has a flushed provider/model heading and an exit-status footer.
Model output and diagnostics stream to stdout for capture with `tee`.
Failed runs do not prevent later models from running; the script exits nonzero
if any run fails. Invalid input, failed discovery, or an empty model list fails
before running models. Ctrl+C stops the runner.

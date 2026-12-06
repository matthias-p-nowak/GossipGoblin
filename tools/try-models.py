#!/usr/bin/env python3
"""Run a prompt file against every model listed by pi, streaming results for tee."""

import argparse
import json
import os
from pathlib import Path
import subprocess
import sys
import time
from urllib.request import Request, urlopen


# Loading is separate from the five-minute prompt execution budget.
LOAD_TIMEOUT_SECONDS = 1800
RUN_TIMEOUT_SECONDS = 300
UNLOAD_TIMEOUT_SECONDS = 60  # Bound remote cleanup separately from inference.


def provider_api_key(provider: str) -> str | None:
    """Read the provider's pi API key without exposing credential values."""
    override = os.environ.get("LLAMA_SERVER_API_KEY") or os.environ.get("LLAMA_API_KEY")
    if override:
        return override
    agent_dir = Path(os.environ.get("PI_CODING_AGENT_DIR", "~/.pi/agent")).expanduser()
    try:
        credentials = json.loads((agent_dir / "auth.json").read_text())
    except FileNotFoundError:
        return None
    except (OSError, ValueError):
        raise ValueError("cannot read pi auth.json credentials") from None
    if not isinstance(credentials, dict):
        raise ValueError("invalid pi auth.json: expected an object")
    credential = credentials.get(provider)
    if credential is None:
        return None
    if not isinstance(credential, dict) or credential.get("type") != "api_key":
        raise ValueError("pi provider credential must be an API key")
    key = credential.get("key")
    if not isinstance(key, str) or not key:
        raise ValueError("pi provider credential has no API key")
    if key.startswith(("$$", "$!")):
        return key[1:]
    if key.startswith("!"):
        raise ValueError("command-based pi API keys require LLAMA_SERVER_API_KEY")
    if key.startswith("$"):
        variable = key[2:-1] if key.startswith("${") and key.endswith("}") else key[1:]
        stored_env = credential.get("env", {})
        if not isinstance(stored_env, dict):
            raise ValueError("invalid pi credential environment")
        resolved = stored_env.get(variable, os.environ.get(variable))
        if not isinstance(resolved, str) or not resolved:
            raise ValueError("pi API key environment reference is unset")
        return resolved
    return key


def model_request(provider: str, path: str, deadline: float,
                  payload: dict | None = None) -> dict:
    """Send authenticated llama.cpp JSON within a lifecycle deadline."""
    remaining = deadline - time.monotonic()
    if remaining <= 0:
        raise TimeoutError("model lifecycle deadline exceeded")
    base_url = provider.removeprefix("llama-server=").rstrip("/")
    headers = {"Content-Type": "application/json"}
    if api_key := provider_api_key(provider):
        headers["Authorization"] = f"Bearer {api_key}"
    data = json.dumps(payload).encode() if payload is not None else None
    with urlopen(Request(base_url + path, data=data, headers=headers),
                 timeout=remaining) as response:
        result = json.load(response)
    if not isinstance(result, dict):
        raise ValueError("invalid llama.cpp response: expected an object")
    return result


def load_model(provider: str, model: str) -> None:
    """Wait for a llama.cpp model to load before starting the prompt timer."""
    if not provider.startswith("llama-server="):
        print("Preload skipped: provider has no llama.cpp load endpoint.", flush=True)
        return
    base_url = provider.removeprefix("llama-server=").rstrip("/")
    deadline = time.monotonic() + LOAD_TIMEOUT_SECONDS
    print("Loading model (separate from the five-minute prompt limit)...", flush=True)
    load_requested = False
    while True:
        models = model_request(provider, "/models", deadline).get("data", [])
        entry = next((entry for entry in models
                      if entry.get("id") == model
                      or model in entry.get("aliases", [])), None)
        if entry is None:
            raise ValueError(f"model not found at {base_url}/models: {model}")
        status = entry.get("status")
        if status is None or status.get("value") == "loaded":
            print("Model ready.", flush=True)
            return
        if status.get("failed"):
            raise ValueError(f"server reported model load failure: {model}")
        if not load_requested:
            if status.get("value") not in ("loading", "downloading"):
                if model_request(provider, "/models/load", deadline,
                                 {"model": model}).get("success") is not True:
                    raise ValueError(f"server rejected model load: {model}")
            load_requested = True
        remaining = deadline - time.monotonic()
        if remaining <= 0:
            raise TimeoutError("model loading exceeded 30 minutes")
        time.sleep(min(1, remaining))


def unload_model(provider: str, model: str) -> None:
    """Unload timed-out remote inference and confirm cleanup before continuing."""
    if not provider.startswith("llama-server="):
        print("Remote cleanup unsupported for this provider; only pi was stopped.", flush=True)
        return
    deadline = time.monotonic() + UNLOAD_TIMEOUT_SECONDS
    print("Unloading timed-out model (cleanup limit: 60 seconds)...", flush=True)
    if model_request(provider, "/models/unload", deadline,
                     {"model": model}).get("success") is not True:
        raise ValueError("server rejected model unload")
    while True:
        models = model_request(provider, "/models", deadline).get("data", [])
        entry = next((entry for entry in models
                      if entry.get("id") == model
                      or model in entry.get("aliases", [])), None)
        if entry is None or not isinstance(entry.get("status"), dict):
            raise ValueError("cannot confirm model unload: router status unavailable")
        if entry["status"].get("value") == "unloaded":
            print("Model unloaded.", flush=True)
            return
        remaining = deadline - time.monotonic()
        if remaining <= 0:
            raise TimeoutError("model unloading exceeded 60 seconds")
        time.sleep(min(1, remaining))


def list_models() -> list[tuple[str, str]]:
    """Read provider/model pairs from pi's whitespace-separated model table."""
    result = subprocess.run(
        ["pi", "--list-models"], capture_output=True, text=True, check=True
    )
    if result.stderr:
        print(result.stderr, end="", file=sys.stderr, flush=True)
    lines = [line.split() for line in result.stdout.splitlines() if line.strip()]
    if not lines:
        raise ValueError("pi --list-models returned no models")
    if lines[0][:2] != ["provider", "model"]:
        raise ValueError("unexpected pi --list-models table header")
    models = []
    for fields in lines[1:]:
        if len(fields) < 2:
            raise ValueError("incomplete row in pi --list-models output")
        models.append((fields[0], fields[1]))
    if not models:
        raise ValueError("pi --list-models returned no models")
    return models


def main() -> int:
    """Validate the prompt, run all models, and report whether any run failed."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("prompt_file", help="prompt file to pass to each model")
    args = parser.parse_args()
    try:
        # Check readability before starting any model calls.
        with Path(args.prompt_file).open("rb"):
            pass
        models = list_models()
        failed = False
        for provider, model in models:
            print(f"\n# Provider: {provider} | Model: {model}\n", flush=True)
            try:
                load_model(provider, model)
            except (OSError, ValueError) as error:
                print(f"Preload failed: {error}", flush=True)
                returncode = 1
            else:
                print("Running prompt (time limit: 300 seconds)...", flush=True)
                prompt_started = time.monotonic()
                try:
                    try:
                        result = subprocess.run(
                            [
                                "pi", "--provider", provider, "--model", model,
                                "-p", f"@{args.prompt_file}",
                            ],
                            stdin=subprocess.DEVNULL,
                            stderr=subprocess.STDOUT,
                            timeout=RUN_TIMEOUT_SECONDS,
                            check=False,
                        )
                        returncode = result.returncode
                    finally:
                        prompt_elapsed = time.monotonic() - prompt_started
                        print(f"\nPrompt elapsed: {prompt_elapsed:.2f} seconds", flush=True)
                except subprocess.TimeoutExpired:
                    print("\nPrompt timed out after 300 seconds.", flush=True)
                    returncode = 124
                    try:
                        unload_model(provider, model)
                    except (OSError, ValueError) as error:
                        print(f"Remote cleanup failed: {error}. Stopping batch.", flush=True)
                        print(f"\n=== Exit status: {returncode} ===", flush=True)
                        return 1
            print(f"\n=== Exit status: {returncode} ===", flush=True)
            failed = failed or returncode != 0
        return 1 if failed else 0
    except subprocess.CalledProcessError as error:
        print(f"try-models: model discovery failed (exit {error.returncode})",
              file=sys.stderr)
        if error.stderr:
            print(error.stderr, end="", file=sys.stderr)
        return 1
    except (OSError, ValueError) as error:
        print(f"try-models: {error}", file=sys.stderr)
        return 1
    except KeyboardInterrupt:
        print("\ntry-models: interrupted", file=sys.stderr)
        return 130


if __name__ == "__main__":
    sys.exit(main())

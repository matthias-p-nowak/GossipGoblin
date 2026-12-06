#!/usr/bin/env python3
"""Run a prompt file against every model listed by pi, streaming results for tee."""

import argparse
from pathlib import Path
import subprocess
import sys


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
            print(f"\n=== Provider: {provider} | Model: {model} ===", flush=True)
            result = subprocess.run(
                [
                    "pi", "--provider", provider, "--model", model,
                    "--mode", "json", "-p", f"@{args.prompt_file}",
                ],
                stdin=subprocess.DEVNULL,
                stderr=subprocess.STDOUT,
                check=False,
            )
            print(f"\n=== Exit status: {result.returncode} ===", flush=True)
            failed = failed or result.returncode != 0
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

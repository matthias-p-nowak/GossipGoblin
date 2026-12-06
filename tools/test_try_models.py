"""Focused checks for model readiness and prompt timeout handling."""

import contextlib
import importlib.util
import io
import json
from pathlib import Path
import subprocess
import unittest
from unittest.mock import patch


spec = importlib.util.spec_from_file_location(
    "try_models", Path(__file__).with_name("try-models.py")
)
runner = importlib.util.module_from_spec(spec)
spec.loader.exec_module(runner)


class LoadModelTests(unittest.TestCase):
    """Exercise HTTP load orchestration without contacting a model server."""

    def load(self, responses):
        """Run a preload with queued JSON responses and capture HTTP requests."""
        with patch.object(runner, "urlopen", side_effect=[
            io.BytesIO(json.dumps(response).encode()) for response in responses
        ]) as http, patch.object(runner.time, "sleep"), contextlib.redirect_stdout(io.StringIO()):
            runner.load_model("llama-server=http://localhost:9931/", "test-model")
        return http.call_args_list

    def test_waits_for_readiness_after_load(self):
        """A load acknowledgement alone must not start inference."""
        calls = self.load([
            {"data": [{"id": "test-model", "status": {"value": "unloaded"}}]},
            {"success": True},
            {"data": [{"id": "test-model", "status": {"value": "loading"}}]},
            {"data": [{"id": "test-model", "status": {"value": "loaded"}}]},
        ])
        self.assertEqual([call.args[0].full_url for call in calls], [
            "http://localhost:9931/models", "http://localhost:9931/models/load",
            "http://localhost:9931/models", "http://localhost:9931/models",
        ])
        self.assertEqual(json.loads(calls[1].args[0].data), {"model": "test-model"})

    def test_ready_and_single_model_servers_need_no_post(self):
        """Ready router models and single-model servers avoid a load request."""
        for entry in [
            {"id": "test-model", "status": {"value": "loaded"}},
            {"id": "test-model"},
            {"id": "canonical", "aliases": ["test-model"], "status": {"value": "loaded"}},
        ]:
            with self.subTest(entry=entry):
                self.assertEqual(len(self.load([{"data": [entry]}])), 1)

    def test_rejects_failed_or_missing_models_and_failed_load(self):
        """Server-side errors fail preload instead of starting a prompt."""
        for responses in [
            [{"data": []}],
            [{"data": [{"id": "test-model", "status": {"value": "unloaded", "failed": True}}]}],
            [{"data": [{"id": "test-model", "status": {"value": "unloaded"}}]}, {"success": False}],
        ]:
            with self.subTest(responses=responses), self.assertRaises(ValueError):
                self.load(responses)

    def test_loading_budget_is_separate_and_bounded(self):
        """A model stuck loading eventually fails without consuming prompt time."""
        with patch.object(runner, "LOAD_TIMEOUT_SECONDS", 0), self.assertRaises(TimeoutError):
            self.load([])

    def test_other_providers_do_not_call_http(self):
        """Providers without a llama-server URL retain their normal invocation."""
        with patch.object(runner, "urlopen") as http, contextlib.redirect_stdout(io.StringIO()):
            runner.load_model("other", "test-model")
        http.assert_not_called()


class RunnerTests(unittest.TestCase):
    """Verify timeouts and preload errors do not stop subsequent models."""

    def test_preload_failure_and_prompt_timeout_continue(self):
        """Skip failed loads, limit each prompt, and preserve readable streaming."""
        events = []

        def preload(provider, model):
            """Record readiness before allowing the corresponding prompt."""
            events.append(("load", model))
            if model == "bad-load":
                raise OSError("server unavailable")

        def run(command, **kwargs):
            """Simulate one timeout followed by one successful prompt."""
            model = command[4]
            events.append(("run", model))
            self.assertEqual(kwargs["timeout"], 300)
            self.assertEqual(kwargs["stderr"], subprocess.STDOUT)
            self.assertNotIn("stdout", kwargs)
            self.assertNotIn("--mode", command)
            if model == "slow":
                raise subprocess.TimeoutExpired(command, 300)
            print("Readable response")
            return subprocess.CompletedProcess(command, 0)

        output = io.StringIO()
        with patch("sys.argv", ["try-models.py", __file__]), \
             patch.object(runner, "list_models", return_value=[("local", model) for model in ["bad-load", "slow", "good"]]), \
             patch.object(runner, "load_model", side_effect=preload), \
             patch.object(runner.subprocess, "run", side_effect=run), \
             contextlib.redirect_stdout(output):
            self.assertEqual(runner.main(), 1)
        self.assertEqual(events, [
            ("load", "bad-load"), ("load", "slow"), ("run", "slow"),
            ("load", "good"), ("run", "good"),
        ])
        self.assertIn("=== Exit status: 124 ===", output.getvalue())
        self.assertIn("=== Exit status: 0 ===", output.getvalue())
        self.assertIn("Readable response", output.getvalue())


if __name__ == "__main__":
    unittest.main()

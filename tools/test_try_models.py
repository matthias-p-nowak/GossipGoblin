"""Focused checks for model readiness and prompt timeout handling."""

import contextlib
import importlib.util
import io
import json
from pathlib import Path
import subprocess
import unittest
from unittest.mock import patch
from unittest.mock import mock_open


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
        ]) as http, patch.object(runner, "provider_api_key", return_value="test-secret"), \
             patch.object(runner.time, "sleep"), contextlib.redirect_stdout(io.StringIO()):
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
        for call in calls:
            self.assertEqual(call.args[0].get_header("Authorization"), "Bearer test-secret")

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


class UnloadModelTests(unittest.TestCase):
    """Ensure timeout cleanup reaches the server and waits for confirmation."""

    def unload(self, responses):
        """Supply fake HTTP responses while preserving real request construction."""
        with patch.object(runner, "urlopen", side_effect=[
            io.BytesIO(json.dumps(response).encode()) for response in responses
        ]) as http, patch.object(runner, "provider_api_key", return_value="test-secret"), \
             patch.object(runner.time, "sleep"), contextlib.redirect_stdout(io.StringIO()):
            runner.unload_model("llama-server=http://localhost:9931", "slow")
        return http.call_args_list

    def test_authenticated_unload_waits_until_unloaded(self):
        """An acknowledgement is insufficient while the model is still loaded."""
        calls = self.unload([
            {"success": True},
            {"data": [{"id": "slow", "status": {"value": "loaded"}}]},
            {"data": [{"id": "slow", "status": {"value": "unloaded"}}]},
        ])
        self.assertEqual(calls[0].args[0].full_url, "http://localhost:9931/models/unload")
        self.assertEqual(calls[0].args[0].get_method(), "POST")
        self.assertEqual(json.loads(calls[0].args[0].data), {"model": "slow"})
        self.assertEqual(len(calls), 3)
        for call in calls:
            self.assertEqual(call.args[0].get_header("Authorization"), "Bearer test-secret")
            self.assertLessEqual(call.kwargs["timeout"], 60)

    def test_rejected_and_unconfirmed_unload_fail(self):
        """Do not treat unsupported servers or rejected requests as cleaned up."""
        for responses in [
            [{"success": False}],
            [{"success": True}, {"data": []}],
            [{"success": True}, {"data": [{"id": "slow"}]}],
        ]:
            with self.subTest(responses=responses), self.assertRaises(ValueError):
                self.unload(responses)

    def test_unload_has_independent_deadline(self):
        """Stop polling when the cleanup budget expires."""
        with patch.object(runner, "UNLOAD_TIMEOUT_SECONDS", 0), self.assertRaises(TimeoutError):
            self.unload([])


class CredentialTests(unittest.TestCase):
    """Keep provider credentials isolated and never expose keys on errors."""

    def test_provider_key_and_agent_directory(self):
        """Select the exact provider from the configured credential store."""
        credentials = {"local": {"type": "api_key", "key": "test-secret"},
                       "other": {"type": "api_key", "key": "other-secret"}}
        with patch.dict(runner.os.environ, {"PI_CODING_AGENT_DIR": "/workspace/test-agent"}, clear=True), \
             patch("io.open", mock_open(read_data=json.dumps(credentials))) as opened:
            self.assertEqual(runner.provider_api_key("local"), "test-secret")
            self.assertIsNone(runner.provider_api_key("absent"))
            self.assertEqual(opened.call_args.args[0], Path("/workspace/test-agent/auth.json"))

    def test_default_store_path(self):
        """Use pi's singular agent directory by default."""
        with patch.dict(runner.os.environ, {}, clear=True), \
             patch("io.open", mock_open(read_data='{}')) as opened:
            self.assertIsNone(runner.provider_api_key("local"))
            self.assertEqual(opened.call_args.args[0], Path.home() / ".pi/agent/auth.json")

    def test_environment_override_precedence(self):
        """The pi override precedes legacy settings and avoids reading disk."""
        with patch.dict(runner.os.environ, {"LLAMA_SERVER_API_KEY": "pi-override", "LLAMA_API_KEY": "legacy"}, clear=True), \
             patch.object(Path, "read_text") as read:
            self.assertEqual(runner.provider_api_key("local"), "pi-override")
            read.assert_not_called()

    def test_environment_references(self):
        """Resolve stored variables before process variables."""
        for key in ("$TOKEN", "${TOKEN}"):
            credentials = {"local": {"type": "api_key", "key": key, "env": {"TOKEN": "stored"}}}
            with self.subTest(key=key), patch.dict(runner.os.environ, {"TOKEN": "process"}, clear=True), \
                 patch.object(Path, "read_text", return_value=json.dumps(credentials)):
                self.assertEqual(runner.provider_api_key("local"), "stored")

    def test_missing_store_and_malformed_credentials(self):
        """Missing files allow anonymous use; errors contain no credential text."""
        with patch.dict(runner.os.environ, {}, clear=True):
            with patch.object(Path, "read_text", side_effect=FileNotFoundError):
                self.assertIsNone(runner.provider_api_key("local"))
            with patch.object(Path, "read_text", return_value='{"test-secret": invalid}'):
                with self.assertRaises(ValueError) as error:
                    runner.provider_api_key("local")
                self.assertNotIn("test-secret", str(error.exception))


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
             patch.object(runner, "unload_model", side_effect=lambda provider, model: events.append(("unload", model))), \
             patch.object(runner.time, "monotonic", side_effect=[100, 400.05, 1000, 1012.34]), \
             patch.object(runner.subprocess, "run", side_effect=run), \
             contextlib.redirect_stdout(output):
            self.assertEqual(runner.main(), 1)
        self.assertEqual(events, [
            ("load", "bad-load"), ("load", "slow"), ("run", "slow"),
            ("unload", "slow"), ("load", "good"), ("run", "good"),
        ])
        self.assertIn("=== Exit status: 124 ===", output.getvalue())
        self.assertIn("=== Exit status: 0 ===", output.getvalue())
        self.assertIn("Readable response", output.getvalue())
        self.assertIn("Prompt elapsed: 300.05 seconds", output.getvalue())
        self.assertIn("Prompt elapsed: 12.34 seconds", output.getvalue())
        self.assertEqual(output.getvalue().count("Prompt elapsed:"), 2)

    def test_cleanup_failure_stops_batch(self):
        """Never launch another prompt when remote cleanup fails."""
        output = io.StringIO()
        with patch("sys.argv", ["try-models.py", __file__]), \
             patch.object(runner, "list_models", return_value=[("local", "slow"), ("local", "next")]), \
             patch.object(runner, "load_model") as load, \
             patch.object(runner, "unload_model", side_effect=OSError("unload unavailable")), \
             patch.object(runner.time, "monotonic", side_effect=[100, 400]), \
             patch.object(runner.subprocess, "run", side_effect=subprocess.TimeoutExpired("pi", 300)), \
             contextlib.redirect_stdout(output):
            self.assertEqual(runner.main(), 1)
        load.assert_called_once_with("local", "slow")
        self.assertIn("Remote cleanup failed", output.getvalue())
        self.assertIn("=== Exit status: 124 ===", output.getvalue())
        self.assertLess(output.getvalue().index("Prompt elapsed: 300.00 seconds"),
                        output.getvalue().index("Remote cleanup failed"))


if __name__ == "__main__":
    unittest.main()

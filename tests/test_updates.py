"""Exercise optional release suggestions in a disposable Git repo, without network access."""

from contextlib import chdir
from datetime import date, timedelta
import importlib.util
import json
from pathlib import Path
import subprocess
import tempfile
import unittest
from unittest.mock import patch


SCRIPT = Path(__file__).resolve().parents[1] / "scripts/check-updates.py"
spec = importlib.util.spec_from_file_location("check_updates", SCRIPT)
updates = importlib.util.module_from_spec(spec)
spec.loader.exec_module(updates)
TODAY = date(2026, 12, 20)


class SuggestionTests(unittest.TestCase):
    def setUp(self):
        directory = self.enterContext(tempfile.TemporaryDirectory())
        self.enterContext(chdir(directory))
        subprocess.run(["git", "init", "-q"], check=True)
        self.client = self.enterContext(patch.object(updates, "HTTPSConnection"))
        self.response = self.client.return_value.getresponse.return_value
        self.response.status = 200
        self.response.read.return_value = json.dumps(
            {"tag_name": "v4.10.0", "draft": False, "prerelease": False}
        ).encode()

    def test_first_use_cooldown_numeric_comparison_and_single_offer(self):
        message = updates.suggestion("v4.9.0", TODAY)
        self.assertEqual("v4.9.0 → v4.10.0 https://github.com/vladleesi/agent-guidelines/releases/tag/v4.10.0", message)
        self.client.assert_called_once_with("api.github.com", timeout=5)
        self.client.return_value.request.assert_called_once_with(
            "GET", "/repos/vladleesi/agent-guidelines/releases/latest", headers={"User-Agent": "agent-guidelines"})
        self.assertEqual("v4.10.0", updates.config("lastOffered"))
        self.assertIsNone(updates.suggestion("v4.9.0", TODAY + timedelta(days=29)))
        self.assertEqual(1, self.client.call_count)
        self.assertIsNone(updates.suggestion("v4.9.0", TODAY + timedelta(days=30)))
        self.assertEqual(2, self.client.call_count)

    def test_opt_out_ambiguous_state_and_bad_pins_skip_before_network(self):
        for key, value in (("updates", "off"), ("lastCheck", "yesterday"), ("lastOffered", "unknown")):
            updates.config(key, value)
            self.assertIsNone(updates.suggestion("v4.9.0", TODAY))
            subprocess.run(["git", "config", "--local", "--unset", "agentGuidelines." + key], check=True)
        self.assertIsNone(updates.suggestion("main", TODAY))
        updates.config("updates", "on")
        subprocess.run(["git", "config", "--local", "--add", "agentGuidelines.updates", "off"], check=True)
        self.assertIsNone(updates.suggestion("v4.9.0", TODAY))
        self.client.assert_not_called()
        self.assertIsNone(updates.config("lastCheck"))

    def test_failed_attempt_observes_cooldown_and_never_offers_untrusted_text(self):
        self.response.status = 302
        self.assertIsNone(updates.suggestion("v4.9.0", TODAY))
        self.assertEqual(TODAY.isoformat(), updates.config("lastCheck"))
        self.response.status = 200
        self.assertIsNone(updates.suggestion("v4.9.0", TODAY))
        self.assertEqual(1, self.client.call_count)
        for i, body in enumerate((b"bad json", b"[]", b'{"tag_name": "v5.0.0", "draft": true}',
                                  b'{"tag_name": "v5.0.0\\ntext", "draft": false, "prerelease": false}'), 1):
            self.response.read.return_value = body
            self.assertIsNone(updates.suggestion("v4.9.0", TODAY + timedelta(days=30*i)))
        self.assertIsNone(updates.config("lastOffered"))

    def test_unwritable_state_or_network_failure_do_not_prompt(self):
        with patch.object(updates, "config", side_effect=[None, None, None, PermissionError()]):
            self.assertIsNone(updates.suggestion("v4.9.0", TODAY))
        self.client.assert_not_called()
        self.client.return_value.request.side_effect = TimeoutError()
        self.assertIsNone(updates.suggestion("v4.9.0", TODAY))
        self.assertIsNone(updates.config("lastOffered"))
        self.assertEqual(TODAY.isoformat(), updates.config("lastCheck"))

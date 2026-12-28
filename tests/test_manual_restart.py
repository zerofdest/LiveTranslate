"""Manual restart uses the native exit handshake and keeps committed settings intact."""
from copy import deepcopy
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import threading
import unittest
from unittest.mock import Mock, patch

from livetranslate.config import settings as store
from livetranslate.config.defaults import STARTUP_CONFIG
from livetranslate.desktop import host, runtime
from livetranslate.launch_entry import RESTART_EXIT_CODE


class ManualRestartTests(unittest.TestCase):
    def setUp(self):
        self.folder = TemporaryDirectory()
        self.addCleanup(self.folder.cleanup)
        self.settings_path = Path(self.folder.name) / "settings.json"
        self.saved = {"translation_backend": "openai_compatible", "asr_language": "auto"}
        self.settings_path.write_text(json.dumps(self.saved), encoding="utf-8")
        settings_patch = patch.object(store, "SETTINGS_FILE", self.settings_path)
        settings_patch.start()
        self.addCleanup(settings_patch.stop)
        ack_patch = patch.object(runtime, "managed_request", side_effect=lambda action, **kw: {
            "revision": kw["revision"],
        })
        self.ack = ack_patch.start()
        self.addCleanup(ack_patch.stop)

    def app(self, managed=True, emit=None):
        self.emit = emit if emit is not None else Mock()
        app = runtime.Runtime(deepcopy(STARTUP_CONFIG), self.saved, managed,
                              None, None, Mock(), self.emit)
        self.addCleanup(app.close)
        app._pipeline = Mock()
        return app

    def test_manual_restart_without_rewriting_settings(self):
        app = self.app()
        initial = app.settings()
        before = self.settings_path.read_bytes()
        result = app.handle("restart", {})
        self.assertEqual(result, {"restart": True})
        self.assertEqual(app.handle("restart", {}), result)
        self.emit.assert_called_once_with("restart", {})
        self.assertEqual(app.settings(), initial)
        self.assertEqual(self.settings_path.read_bytes(), before)
        self.assertEqual(app.service.revision, 0)
        self.ack.assert_not_called()
        with self.assertRaises(RuntimeError):
            app.handle("patch", {"changes": {"overlay_x": 5}})
        with self.assertRaises(RuntimeError):
            app.handle("source", {"language": "ja"})
        self.assertEqual(app.close(), RESTART_EXIT_CODE)
        self.assertEqual(app.close(), RESTART_EXIT_CODE)
        app._pipeline.stop.assert_called_once()

    def test_wait_for_pending_ordinary_commit_before_restart(self):
        restarted = threading.Event()
        events = []
        def emit(event, data):
            events.append((event, data))
            if event == "restart":
                restarted.set()
        app = self.app(emit=emit)
        self.ack.side_effect = [OSError("simulated timeout"), {"revision": 1}]
        result = app.handle("patch", {"changes": {"overlay_x": 42}})
        self.assertFalse(result["restart"])
        self.assertFalse(app._pending["restart"])
        before = self.settings_path.read_bytes()
        self.assertEqual(app.handle("restart", {}), {"restart": False})
        self.assertEqual(app.handle("restart", {}), {"restart": False})
        self.assertFalse(restarted.is_set())
        with self.assertRaises(RuntimeError):
            app.handle("patch", {"changes": {"overlay_x": 43}})
        # The real maintenance loop retries the identical persisted revision.
        app._maintenance = threading.Thread(target=app._maintain, daemon=True)
        app._maintenance.start()
        self.assertTrue(restarted.wait(4))
        self.assertEqual(self.ack.call_count, 2)
        self.assertEqual(self.ack.call_args_list[0], self.ack.call_args_list[1])
        self.assertEqual(app.service.revision, 1)
        self.assertEqual(self.settings_path.read_bytes(), before)
        self.assertEqual(app.config_status()["acknowledged"], 1)
        self.assertEqual([name for name, _ in events].count("restart"), 1)
        self.assertEqual(app.close(), RESTART_EXIT_CODE)
        app._pipeline.stop.assert_called_once()

    def test_no_restart_if_pending_settings_cannot_be_acknowledged_on_close(self):
        app = self.app()
        self.ack.side_effect = OSError("simulated timeout")
        app.handle("patch", {"changes": {"overlay_x": 42}})
        self.assertEqual(app.handle("restart", {}), {"restart": False})
        self.assertEqual(app.close(), 0)
        self.assertNotIn(("restart", {}), [call.args for call in self.emit.call_args_list])
        app._pipeline.stop.assert_called_once()

    def test_unmanaged_restart_runs_existing_relaunch_after_cleanup(self):
        app = self.app(managed=False)
        order = []
        app._pipeline.stop.side_effect = lambda: order.append("stop")
        with patch.object(runtime, "restart_after_exit", side_effect=lambda: order.append("relaunch")) as restart:
            self.assertEqual(app.handle("restart", {}), {"restart": True})
            self.assertEqual(app.close(), 0)
            self.assertEqual(app.close(), 0)
            restart.assert_called_once_with()
        self.assertEqual(order, ["stop", "relaunch"])
        self.ack.assert_not_called()

    def test_manual_restart_also_works_if_pipeline_start_failed(self):
        app = self.app()
        app._startup_failed = True
        disk = self.settings_path.read_bytes()
        self.assertEqual(app.handle("restart", {}), {"restart": True})
        self.assertEqual(self.settings_path.read_bytes(), disk)
        self.assertEqual(app.close(), RESTART_EXIT_CODE)

    def test_manual_restart_can_complete_an_already_approved_settings_restart(self):
        app = self.app()
        app._restart = True  # A settings response has already authorized exit.
        self.assertEqual(app.handle("restart", {}), {"restart": True})
        self.emit.assert_called_once_with("restart", {})
        self.assertEqual(app.close(), RESTART_EXIT_CODE)

    def test_host_accepts_only_running_main_restart(self):
        desktop = host.Desktop()
        desktop.runtime = self.app()
        desktop.setup = False
        self.addCleanup(desktop.obs.close)
        for view in ("settings", "subtitle"):
            with self.assertRaises(ValueError):
                desktop.dispatch(view, "restart", {})
        desktop.setup = True
        with self.assertRaises(ValueError):
            desktop.dispatch("main", "restart", {})
        desktop.setup = False
        with self.assertRaises(ValueError):
            desktop.dispatch("main", "restart", {"unexpected": True})
        self.assertEqual(desktop.dispatch("main", "restart", {}), {"restart": True})
        self.emit.assert_called_once_with("restart", {})


if __name__ == "__main__":
    unittest.main()

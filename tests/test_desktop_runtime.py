"""Exercise the Python desktop adapter without WebView2, audio or model files."""
from copy import deepcopy
from dataclasses import replace
import hashlib
import json
import logging
import subprocess
import sys
import threading
from types import SimpleNamespace
from unittest.mock import Mock

import pytest

from livetranslate.asr.crispasr import ASRSettings, VADReading
from livetranslate.asr.local_settings import ASR_MODELS, CRISPASR_SETTINGS
from livetranslate.config import settings as store
from livetranslate.config.defaults import ASR_DEFAULT, HAAS_ASR_MODEL, STARTUP_CONFIG
from livetranslate.desktop import runtime
from livetranslate.launch_entry import RESTART_EXIT_CODE


@pytest.fixture
def desktop(monkeypatch, tmp_path):
    path = tmp_path / "settings.json"
    monkeypatch.setattr(store, "SETTINGS_FILE", path)
    saved = {
        "translation_backend": "openai_compatible", "asr_language": "auto",
        CRISPASR_SETTINGS: {"model_path": str(tmp_path)},
        "subtitle_mode": {"enabled": True, "lines": [
            {"type": "primary_translation"}, {"type": "translation", "lang": "zh-hant"},
            {"type": "translation", "lang": "fr", "enabled": False},
        ]},
    }
    events = []
    trace = Mock()
    ack = Mock(side_effect=lambda action, **params: {"revision": params["revision"]})
    monkeypatch.setattr(runtime, "managed_request", ack)
    app = runtime.Runtime(deepcopy(STARTUP_CONFIG), saved, True, None, None,
                          trace, lambda name, msg: events.append((name, msg)))
    app.service._glossary_path = tmp_path / "glossary_index.json"
    yield app, events, path, trace, ack
    app.close()


def test_fresh_process_can_import_runtime_and_controller_without_native_services():
    code = """
import sys, types
sys.modules['pyaudiowpatch'] = types.ModuleType('pyaudiowpatch')
from livetranslate.desktop import runtime
from livetranslate.pipeline import controller
assert 'livetranslate.desktop.host' not in sys.modules
"""
    subprocess.run([sys.executable, "-c", code], check=True, timeout=15)


def test_editor_draft_preserves_quick_changes_and_reset_is_atomic(desktop):
    app, events, path, _, ack = desktop
    baseline = app.settings()
    patch = {"target_language": "ja", "overlay_x": 3, "overlay_y": 4,
             "subtitle_mode": {"window_x": 50, "window_y": 60}}
    app.handle("patch", {"changes": patch})
    first = app.handle("commit", {"baseline": baseline, "settings": {**baseline, "timeout": 12}})
    settings = first["settings"]
    assert not first["restart"]
    assert settings["target_language"] == "ja" and settings["timeout"] == 12
    assert settings["overlay_x"] == 3 and settings["subtitle_mode"]["window_x"] == 50
    app.handle("commit", {"baseline": settings, "settings": settings, "resetPositions": True})
    persisted = json.loads(path.read_text(encoding="utf-8"))
    assert persisted["overlay_x"] is persisted["overlay_y"] is None
    sub = persisted["subtitle_mode"]
    assert sub["window_x"] is sub["window_y"] is None
    assert persisted == app.settings()
    before = path.read_bytes()
    with pytest.raises(ValueError):
        app.handle("patch", {"changes": {CRISPASR_SETTINGS: {"neg_threshold": .99}}})
    assert path.read_bytes() == before
    assert [call.kwargs["revision"] for call in ack.call_args_list] == [1, 2, 3]
    assert [event for event, _ in events].count("settings") == 3


def test_source_switch_verifies_optional_download_and_remembers_dismissal(desktop, monkeypatch, tmp_path):
    app, _, _, _, _ = desktop
    asset = replace(ASR_MODELS[HAAS_ASR_MODEL], sha256=hashlib.sha256(b"valid").hexdigest())
    monkeypatch.setitem(ASR_MODELS, HAAS_ASR_MODEL, asset)
    request = {"language": "ja"}
    (tmp_path / asset.filename).write_bytes(b"invalid")
    result = app.handle("source", request)
    assert result["needsDownload"] == HAAS_ASR_MODEL and result["directory"] == str(tmp_path)
    assert result["settings"]["asr_language"] == "ja"
    assert result["settings"][CRISPASR_SETTINGS]["asr_model"] == ASR_DEFAULT
    app.handle("source", {**request, "dismiss": True})
    app.handle("source", {"language": "en"})
    assert "needsDownload" not in app.handle("source", request)
    (tmp_path / asset.filename).write_bytes(b"valid")
    assert app.handle("source", request)["needsConfirm"] == HAAS_ASR_MODEL
    reply = app.handle("source", {**request, "confirm": True})
    assert reply["restart"] and reply["settings"][CRISPASR_SETTINGS]["asr_model"] == HAAS_ASR_MODEL
    assert app.close() == RESTART_EXIT_CODE


def test_switch_away_from_haas_publishes_language_and_model_together(monkeypatch, tmp_path):
    monkeypatch.setattr(store, "SETTINGS_FILE", tmp_path / "settings.json")
    saved = {CRISPASR_SETTINGS: {"asr_model": HAAS_ASR_MODEL, "model_path": str(tmp_path)}}
    app = runtime.Runtime(deepcopy(STARTUP_CONFIG), saved, True, None, None,
                          Mock(), Mock())
    ack = Mock(return_value={"revision": 1})
    monkeypatch.setattr(runtime, "managed_request", ack)
    assert app.settings()["asr_language"] == "ja"
    assert app.handle("source", {"language": "en"})["needsDownload"] == ASR_DEFAULT
    asset = replace(ASR_MODELS[ASR_DEFAULT], sha256=hashlib.sha256(b"cohere").hexdigest())
    monkeypatch.setitem(ASR_MODELS, ASR_DEFAULT, asset)
    (tmp_path / asset.filename).write_bytes(b"corrupt")
    assert app.handle("source", {"language": "en", "confirm": True})["needsDownload"] == ASR_DEFAULT
    ack.assert_not_called()
    (tmp_path / asset.filename).write_bytes(b"cohere")
    result = app.handle("source", {"language": "en", "confirm": True})
    assert result["restart"]
    ack.assert_called_once()
    committed = ack.call_args.kwargs["saved"]
    assert committed["asr_language"] == "en"
    assert committed[CRISPASR_SETTINGS]["asr_model"] == ASR_DEFAULT
    assert app.close() == RESTART_EXIT_CODE


def test_restart_waits_for_launcher_ack_and_drains_once(desktop, monkeypatch):
    app, events, _, trace, ack = desktop
    pipeline = Mock()
    monkeypatch.setitem(sys.modules, "livetranslate.pipeline.controller",
                        SimpleNamespace(LiveTranslateApp=Mock(return_value=pipeline)))
    ack.side_effect = [OSError("simulated timeout"), {"revision": 1}]
    notified = threading.Event()
    emit = app._emit
    app._emit = lambda event, data: notified.set() if event == "restart" else emit(event, data)
    app.start()
    trace.assert_called_once()
    result = app.handle("patch", {"changes": {CRISPASR_SETTINGS: {"asr_model": HAAS_ASR_MODEL}}})
    assert not result["restart"]
    assert any(event == "warning" for event, _ in events)
    assert notified.wait(4)
    assert ack.call_args_list[0] == ack.call_args_list[1]
    assert app.close() == app.close() == RESTART_EXIT_CODE
    pipeline.stop.assert_called_once()


def test_real_fifo_and_preload_publish_structured_events(desktop, monkeypatch):
    # Only the OS audio API and inference clients are substituted. Real capture,
    # ASR handoff, FIFO, same-language bypass and shutdown run in the controller.
    if "pyaudiowpatch" not in sys.modules:
        monkeypatch.setitem(sys.modules, "pyaudiowpatch", SimpleNamespace())
    from livetranslate.pipeline import controller

    app, events, _, trace, _ = desktop
    audio = Mock(source_revision=1)
    stopped = threading.Event()
    audio.stop.side_effect = stopped.set
    def get_audio(timeout):
        stopped.wait(timeout)
        return None

    audio.get_audio.side_effect = get_audio
    monkeypatch.setattr(controller, "AudioCapture", Mock(return_value=audio))
    engine = Mock(generation=1, model_failed=False)
    engine.settings = ASRSettings.from_settings(app.settings()[CRISPASR_SETTINGS], "auto")
    engine.model_ready = threading.Event()
    engine.model_ready.set()
    app._preloaded = engine
    translator = Mock(last_usage=(11, 6), last_cost=0, uses_plamo_gateway=False, uses_shared_source_history=False)
    translator.translate.return_value = "Good morning"
    extra = translator.with_target_language.return_value = Mock(last_usage=(3, 1), last_cost=0)
    extra.translate.return_value = "早安"
    monkeypatch.setattr(controller, "Translator", Mock(return_value=translator))
    before = list(logging.getLogger().handlers)
    app.start()
    trace.assert_called_once()
    engine.on_result(1, "おはようございます", 31.5, "ja", 700)
    engine.on_result(1, "Morning", 21.5, "en", 600)
    # Closing immediately must still drain both messages.
    assert app.close() == 0
    assert logging.getLogger().handlers == before
    assert [msg["id"] for event, msg in events if event == "message"] == [1, 2]
    assert [msg["text"] for event, msg in events if event == "translation"] == ["Good morning", ""]
    captions = [msg for event, msg in events if event == "subtitle"]
    assert captions == [
        {"id": 1, "update": False, "text": "おはようございます",
         "translations": {"ja": "おはようございます", "en": "Good morning", "": "Good morning", "zh-hant": "早安"}},
        {"id": 2, "update": False, "text": "Morning",
         "translations": {"en": "Morning", "": "Morning", "zh-hant": "早安"}},
    ]
    stats = [msg for event, msg in events if event == "stats"][-1]
    assert stats == {"asr": 2, "translated": 1, "prompt": 17, "completion": 8, "cost": 0.0}
    engine.shutdown.assert_called_once()
    translator.close.assert_called_once()
    json.dumps(events, allow_nan=False)


def test_meter_is_decimated_but_a_disconnect_clears_immediately(monkeypatch):
    emit = Mock()
    display = runtime._Display(emit)
    monkeypatch.setattr(runtime.time, "monotonic", lambda: 10)
    for _ in range(20):
        display.update_monitor(.05, VADReading(.8, .6, .3, "SPEECH"), .07)
    emit.assert_called_once_with("monitor", {"rms": .05, "mic": .07, "vad": {
        "probability": .8, "threshold": .6, "neg_threshold": .3, "status": "SPEECH",
    }})
    for _ in range(20):
        display.update_monitor(0, None)
    assert emit.call_count == 2
    assert emit.call_args.args[1] == {"rms": 0.0, "mic": None, "vad": None}


def test_named_device_failure_opens_audio_settings_and_only_panel_can_retry(desktop, monkeypatch):
    from livetranslate.pipeline import controller

    app, events, *_ = desktop
    audio = Mock(source_revision=1)
    monkeypatch.setattr(controller, "AudioCapture", Mock(return_value=audio))
    pipeline = app._pipeline = controller.LiveTranslateApp(app._config)
    pipeline.set_overlay(app._display)
    pipeline._running = True
    pipeline._configure_crispasr = Mock()
    pipeline.bind_settings(app.service)
    app.handle("patch", {"changes": {"audio_device": "USB", "mic_device": "Headset"}})
    audio.set_devices.assert_called_once_with("USB", "Headset")
    audio.on_device_error("mic_device", "Headset", "disconnected")
    messages = [data for event, data in events if event == "deviceError"]
    assert len(messages) == 1 and messages[0]["device"] == "mic_device"
    assert "Headset" in messages[0]["text"] and "disconnected" in messages[0]["text"]
    app.handle("patch", {"changes": {"overlay_x": 400}})
    audio.retry_failed_devices.assert_not_called()
    current = app.settings()
    app.handle("commit", {"settings": current, "baseline": current})
    audio.retry_failed_devices.assert_called_once()

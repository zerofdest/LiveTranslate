"""Headless regression tests for the actual pipeline methods in main.py.

Load the application class without importing Windows audio or Qt widgets.
"""
import ast
import logging
import queue
import threading
import time
from datetime import datetime
from pathlib import Path
from livetranslate.paths import PACKAGE_DIR, RESOURCE_DIR
from types import SimpleNamespace
from unittest.mock import Mock

import pytest


@pytest.fixture
def pipeline(monkeypatch):
    import sys
    errors = {name: type(name, (Exception,), {}) for name in (
        "APIConnectionError", "APITimeoutError", "AuthenticationError", "APIStatusError"
    )}
    monkeypatch.setitem(sys.modules, "openai", SimpleNamespace(**errors))
    path = PACKAGE_DIR / "pipeline/controller.py"
    tree = ast.parse(path.read_text(encoding="utf-8"))
    node = next(n for n in tree.body if isinstance(n, ast.ClassDef) and n.name == "LiveTranslateApp")
    ns = dict(clear_history=Mock(), queue=queue, threading=threading, time=time, datetime=datetime,
              SubtitleOverlay=object, SubtitleWindow=object, ControlPanel=object,
              log=logging.getLogger(__name__), RepetitionError=type("RepetitionError", (Exception,), {}),
              t=lambda key: key)
    exec(compile(ast.Module(body=[node], type_ignores=[]), str(path), "exec"), ns)
    cls = ns["LiveTranslateApp"]
    app = cls.__new__(cls)
    app._asr_queue = queue.Queue()
    app._translation_queue = queue.Queue()
    app._translation_lock = threading.Lock()
    app._asr_lock = threading.RLock()
    app._asr_generation = 1
    app._accept_asr_results = True
    app._paused = False
    app._running = True
    app._audio = Mock(source_revision=1)
    app._audio.get_audio.return_value = None
    app._crispasr_audio_revision = 1
    app._asr = Mock()
    app._panel = None
    app._config = {"asr": {"language": "ja"}}
    app._overlay = Mock()
    app._subwin = Mock()
    app._subwin.isVisible.return_value = True
    app._subwin.get_target_languages.return_value = {"en", "zh-TW", "ko"}
    app._target_language = "zh-TW"
    app._transcript = Mock()
    for key in ("_asr_count", "_translate_count", "_total_prompt_tokens", "_total_completion_tokens",
                "_input_price", "_output_price", "_msg_id"):
        setattr(app, key, 0)
    app._capture_thread = None
    app._mem_periodic_timer = None
    return app


def test_fifo_includes_extra_languages_same_language_and_errors(pipeline):
    app = pipeline
    calls = []
    completed = []
    first_started = threading.Event()
    release_first = threading.Event()
    history = []

    class Translator:
        last_usage = (2, 3)

        def translate(self, text, source):
            calls.append((text, "zh-TW"))
            if text == "first":
                first_started.set()
                assert release_first.wait(5)
            if text == "error":
                raise TimeoutError("test failure")
            history.append(text)
            return text + " final"

        def with_target_language(self, lang):
            def translate(text, source):
                calls.append((text, lang))
                return text + " " + lang
            return SimpleNamespace(translate=translate)

    app._translator = Translator()
    app._transcript.write_translation.side_effect = lambda msg, text: completed.append(msg)
    app._transcript.finalize_no_translation.side_effect = completed.append
    worker = threading.Thread(target=app._translation_loop, daemon=True)
    worker.start()
    try:
        app._process_segment_text("first", "ja")
        assert first_started.wait(2)
        app._process_segment_text("same", "zh-TW")
        app._process_segment_text("error", "ja")
        for i in range(25):
            app._process_segment_text(f"next{i}", "ja")
        app._process_segment_text("...", "ja")
        assert app._overlay.add_message.call_count == 28
        assert app._translation_queue.qsize() == 27
        assert calls == [("first", "zh-TW")]
        assert completed == []
        app._overlay.update_translation.assert_not_called()
    finally:
        release_first.set()
        app._translation_queue.put(None)
        worker.join(5)
    assert not worker.is_alive()
    expected = [("first", lang) for lang in ("zh-TW", "en", "ko")]
    expected += [("same", lang) for lang in ("en", "ko")]
    expected += [("error", "zh-TW")]
    expected += [(f"next{i}", lang) for i in range(25) for lang in ("zh-TW", "en", "ko")]
    assert calls == expected
    assert completed == list(range(1, 29))
    assert app._overlay.update_translation.call_count == 28
    assert history == ["first"] + [f"next{i}" for i in range(25)]
    assert app._translate_count == 26
    assert app._total_prompt_tokens == 52
    assert app._total_completion_tokens == 78


def test_stop_drains_final_asr_and_translation_before_closing(pipeline):
    app = pipeline
    app._subwin = None
    app._translator = Mock(last_usage=(0, 0))
    app._translator.translate.side_effect = lambda text, source: text
    completed = []
    app._transcript.write_translation.side_effect = lambda msg, text: completed.append(text)
    app._transcript.close.side_effect = lambda: completed.append("closed")
    app._asr.finish.side_effect = lambda: app._on_crispasr_result(1, "final", 0, "ja")
    app._asr_thread = threading.Thread(target=app._asr_loop, daemon=True)
    app._translation_thread = threading.Thread(target=app._translation_loop, daemon=True)
    app._asr_thread.start()
    app._translation_thread.start()
    for i in range(30):
        app._on_crispasr_result(1, f"segment{i}", 0, "ja")
    app.stop()
    assert completed == [f"segment{i}" for i in range(30)] + ["final", "closed"]
    assert app._asr_thread is None and app._translation_thread is None
    assert not app._accept_asr_results


def test_stop_clears_plamo_history_after_final_segment(pipeline, tmp_path):
    from livetranslate.translation.plamo import history

    app = pipeline
    path = tmp_path / "plamo_source_history.txt"
    path.write_text("4\nold\n", encoding="utf-8")
    app.stop.__func__.__globals__["clear_history"].side_effect = lambda: history.clear_history(path)
    app._subwin = None
    app._translator = Mock(uses_plamo_gateway=True, last_usage=(0, 0), last_plamo_warnings=())
    app._translator.record_plamo_source.side_effect = lambda text: history.record_source(text, 4, path)
    app._translator.translate.side_effect = lambda text, source: text
    app._asr.finish.side_effect = lambda: app._on_crispasr_result(1, "final", 0, "ja")
    app._asr_thread = threading.Thread(target=app._asr_loop, daemon=True)
    app._translation_thread = threading.Thread(target=app._translation_loop, daemon=True)
    app._asr_thread.start()
    app._translation_thread.start()
    app._on_crispasr_result(1, "segment", 0, "ja")
    app.stop()
    assert app._translator.record_plamo_source.call_count == 2
    assert path.read_text() == "4\n"

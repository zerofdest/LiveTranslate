"""Recognized speech reaches translation, subtitle windows and transcript storage."""
import queue
import threading
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import Mock

import pytest

from livetranslate.pipeline import controller
from livetranslate.asr.crispasr import VADReading
from livetranslate.storage.transcripts import TranscriptWriter
from livetranslate.translation import history
from livetranslate.ui.overlay import SubtitleOverlay
from livetranslate.ui.subtitle_window import SubtitleWindow

@pytest.fixture
def pipeline(monkeypatch):
    app = object.__new__(controller.LiveTranslateApp)
    app._asr_queue = queue.Queue()
    app._translation_queue = queue.Queue()
    app._translation_lock = threading.Lock()
    app._asr_lock = threading.RLock()
    app._asr_generation = 1
    app._accept_asr_results = True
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



def test_asr_filler_filter_precedes_history_translation_and_subtitles(pipeline):
    app = pipeline
    app._translator = Mock(uses_shared_source_history=True)
    for text in ("", "！？", "うん", "「うん。」", "う、ん", "あああ", "あ、あ！", "哈哈哈", "AAA", "111",
                 "あ", "「あ。」", "  あ ？", "嗯", "A!", "1。"):
        app._process_segment_text(text, "ja")
    assert app._translation_queue.empty()
    assert app._asr_count == app._msg_id == 0
    app._overlay.add_message.assert_not_called()
    app._subwin.update_text.assert_not_called()
    app._transcript.write_original.assert_not_called()
    app._translator.record_source.assert_not_called()
    app._translator.translate.assert_not_called()

    accepted = ("あい", "あ、い。", "OK", "うん、そうだね。", "ああ、そう。", "うん、うん", "1+1")
    for number, text in enumerate(accepted, 1):
        app._process_segment_text(text, "ja")
        assert app._translation_queue.get_nowait() == (number, text, "ja")
    assert app._overlay.add_message.call_count == len(accepted)
    assert app._transcript.write_original.call_count == len(accepted)

def test_stop_drains_final_asr_translation_and_clears_history(pipeline, tmp_path, monkeypatch):
    app = pipeline
    store = history.SourceHistoryStore()
    app._subwin = None
    app._transcript = TranscriptWriter(tmp_path / "transcripts")
    app._transcript.set_enabled(True)
    app._translator = Mock(uses_plamo_gateway=True, uses_shared_source_history=True, last_usage=(0, 0), last_plamo_warnings=())
    app._translator.record_source.side_effect = lambda text, segment_id: store.record(segment_id, text)
    def clear():
        assert store.snapshot() == tuple([*(f"segment{i}" for i in range(10, 30)), "final"])
        store.clear()
    app._translator.clear_shared_history.side_effect = clear
    app._translator.translate.side_effect = lambda text, source: "translated " + text
    app._asr.finish.side_effect = lambda: app._on_crispasr_result(1, "final", 0, "ja", 320)
    app._asr_thread = threading.Thread(target=app._asr_loop, daemon=True)
    app._translation_thread = threading.Thread(target=app._translation_loop, daemon=True)
    app._asr_thread.start()
    app._translation_thread.start()
    for i in range(30):
        app._on_crispasr_result(1, f"segment{i}", 0, "ja", 640)
    app.stop()
    lines = Path(app._transcript.session_paths()["all"]).read_text(encoding="utf-8").splitlines()
    assert [line.strip() for line in lines if line.startswith("  ->")] == [
        *(f"-> translated segment{i}" for i in range(30)), "-> translated final"]
    assert app._translator.record_source.call_count == 31
    assert store.snapshot() == ()
    app._translator.clear_shared_history.assert_called_once()
    assert app._asr_thread is None and app._translation_thread is None
    assert not app._accept_asr_results


def test_segment_updates_real_overlay_subtitle_and_primary_language(pipeline, qt, tmp_path):
    app = pipeline
    overlay, subtitle = SubtitleOverlay({}), SubtitleWindow()
    app._overlay, app._subwin = overlay, subtitle
    app._transcript = TranscriptWriter(tmp_path / "transcripts")
    app._transcript.set_enabled(True)
    app._target_language = "zh-hant"
    app._translator = Mock(uses_plamo_gateway=False, last_usage=(3, 2))
    app._translator.translate.return_value = "繁體譯文"
    try:
        subtitle.show()
        qt.processEvents()
        app._process_segment_text("日本語", "ja")
        app._translation_queue.put(None)
        worker = threading.Thread(target=app._translation_loop, daemon=True)
        worker.start()
        worker.join(5)
        assert not worker.is_alive()
        qt.processEvents()
        assert len(overlay._messages) == 1
        message = overlay._messages[1]
        assert (message._original, message._translated) == ("日本語", "繁體譯文")
        assert subtitle._sentences == [("日本語", {"ja": "日本語", "zh-hant": "繁體譯文", "": "繁體譯文"})]
        app._translator.with_target_language.assert_not_called()
        app._transcript.close()
        text = Path(app._transcript.session_paths()["all"]).read_text(encoding="utf-8")
        assert "日本語\n  -> 繁體譯文" in text
    finally:
        app._transcript.close()
        overlay.close()
        subtitle.close()
        qt.processEvents()

def test_overlay_reuses_style_set_before_show(qt, monkeypatch):
    style = {"bg_color": "#224466"}
    overlay = SubtitleOverlay({}, style=style)
    background = Mock(wraps=overlay._container.setStyleSheet)
    monkeypatch.setattr(overlay._container, "setStyleSheet", background)
    try:
        assert "rgba(34,68,102," in overlay._container.styleSheet()
        overlay.show()
        overlay.apply_style(style)
        background.assert_not_called()
        overlay.apply_style({"bg_color": "#113355"})
        background.assert_called_once()
    finally:
        overlay.close()


def test_overlay_monitor_displays_native_probability_and_thresholds(qt):
    overlay = SubtitleOverlay({})
    try:
        bar = overlay._monitor._vad_bar
        assert bar.isHidden()
        for reading in (
            VADReading(.873, .6, .35, "SPEECH"),
            VADReading(.143, .7, .25, "SPEECH"),
            VADReading(.021, .7, .25, "SILENCE"),
        ):
            worker = threading.Thread(target=overlay.update_monitor, args=(.1, reading))
            worker.start()
            worker.join()
            qt.processEvents()
            assert not bar.isHidden()
            assert bar.reading == reading
            assert f"threshold = {reading.threshold:.1%}" in bar.toolTip()
            assert f"neg_threshold = {reading.neg_threshold:.1%}" in bar.toolTip()
            # Exercise the actual paint path, even under offscreen Qt.
            assert not bar.grab().isNull()

        overlay.update_monitor(0.0, None)
        qt.processEvents()
        assert bar.isHidden() and bar.reading is None
    finally:
        overlay.close()
        qt.processEvents()


def test_main_console_vad_duration_matches_queued_asr_result(pipeline, caplog):
    caplog.set_level("INFO", logger="LiveTranslate")
    app = pipeline
    app._on_crispasr_result(1, "first segment", 12, "ja", 320)
    app._on_crispasr_result(1, "うん", 8, "ja", 256)
    app._on_crispasr_result(1, "second segment", 24, "en", 1600)
    app._on_crispasr_result(0, "stale segment", 36, "en", 2400)
    app._asr_queue.put(None)
    app._asr_loop()
    assert [record.getMessage() for record in caplog.records] == [
        "VAD segment: 320 ms\nCrispASR [ja] (12ms): first segment",
        "VAD segment: 1600 ms\nCrispASR [en] (24ms): second segment",
    ]
    assert app._overlay.add_message.call_count == 2

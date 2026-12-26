"""Recognized speech reaches translation and subtitle windows."""
import queue
import threading
from types import SimpleNamespace
from unittest.mock import Mock

import pytest

from livetranslate.asr.diagnostics import ASRLogFormatter
from livetranslate.pipeline import controller
from livetranslate.translation import history
from livetranslate.ui.overlay import SubtitleOverlay
from livetranslate.ui.subtitle_window import SubtitleWindow

@pytest.fixture
def pipeline(monkeypatch):
    app = object.__new__(controller.LiveTranslateApp)
    app._asr_queue = queue.Queue()
    app._translation_queue = queue.Queue()
    app._translation_lock = threading.Lock()
    app._active_translator = None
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
    app._overlay.update_translation.side_effect = lambda msg, text, elapsed: completed.append(msg)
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
    app._translator.record_source.assert_not_called()
    app._translator.translate.assert_not_called()

    accepted = ("あい", "あ、い。", "OK", "うん、そうだね。", "ああ、そう。", "うん、うん", "1+1")
    for number, text in enumerate(accepted, 1):
        app._process_segment_text(text, "ja")
        assert app._translation_queue.get_nowait() == (number, text, "ja", None, None)
    assert app._overlay.add_message.call_count == len(accepted)


@pytest.mark.parametrize("source,target,extras", [
    ("ja", "ja", {"ja"}),
    ("zh", "zh-hans", {"zh-hant"}),
    ("zh", "zh-hant", {"zh-hans"}),
])
def test_passthrough_publishes_subtitles_without_model_readiness(pipeline, source, target, extras):
    app = pipeline
    app._target_language = target
    app._subwin.get_target_languages.return_value = extras
    app._translator = Mock(uses_plamo_gateway=True, uses_shared_source_history=True)
    app.translation_readiness = Mock()
    app._process_segment_text("Original text", source)
    app._translation_queue.put(None)
    app._translation_loop()

    app.translation_readiness.wait.assert_not_called()
    app._translator.translate.assert_not_called()
    app._translator.with_target_language.assert_not_called()
    app._overlay.update_translation.assert_called_once_with(1, "", 0)
    app._subwin.update_text.assert_called_once_with(
        "Original text", dict.fromkeys({"", source, target, *extras}, "Original text"))
    app._translator.record_source.assert_called_once_with("Original text", 1, replaces_segment_id=None)


def test_normal_asr_result_has_its_own_log_prefix(pipeline, caplog):
    with caplog.at_level("INFO", logger="LiveTranslate"):
        pipeline._process_segment_text("いきましょうか。", "ja", 57, 2432)

    vad, result = caplog.records
    formatter = ASRLogFormatter()
    assert formatter.format(vad) == (
        f"{formatter.formatTime(vad)} [INFO] LiveTranslate: VAD segment: 2432 ms"
    )
    assert formatter.format(result) == (
        f"{formatter.formatTime(result)} [INFO] CrispASR [ja] (57ms): いきましょうか。"
    )


def test_stop_drains_final_asr_translation_and_clears_history(pipeline):
    app = pipeline
    store = history.SourceHistoryStore()
    app._subwin = None
    app._translator = Mock(uses_plamo_gateway=True, uses_shared_source_history=True, last_usage=(0, 0), last_plamo_warnings=())
    app._translator.record_source.side_effect = lambda text, segment_id, **kw: store.record(segment_id, text, **kw)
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
    assert [call.args[1] for call in app._overlay.update_translation.call_args_list] == [
        *(f"translated segment{i}" for i in range(30)), "translated final"]
    assert app._translator.record_source.call_count == 31
    assert store.snapshot() == ()
    app._translator.clear_shared_history.assert_called_once()
    app._translator.close.assert_called_once()
    assert app._asr_thread is None and app._translation_thread is None
    assert not app._accept_asr_results


def test_periodic_previews_and_silence_replacement_in_fifo_history(pipeline):
    app = pipeline
    store = history.SourceHistoryStore()
    app._translator = Mock(uses_plamo_gateway=True, uses_shared_source_history=True,
                           last_usage=(0, 0), last_plamo_warnings=())
    app._translator.record_source.side_effect = lambda text, segment_id, **kw: store.record(segment_id, text, **kw)
    seen = []
    final_text = "固まった文。続きです？最後です。"

    def translate(text, source):
        seen.append((text, store.get_context(2)))
        return text + " translated"

    app._translator.translate.side_effect = translate
    app._translator.with_target_language.return_value.translate.side_effect = translate
    app._translator.with_target_language.return_value.last_plamo_warnings = ()
    for text, history_text, replaces_previous_split in (
        ("前の文。", None, False), ("途中です", "", False),
        ("固まった文。続きです？", "固まった文。", False),
        (final_text, final_text, True),
        ("あ。あ。", "あ。", False),  # Filler filter drops the split result before it is stored.
        ("別の発話です。", "別の発話です。", True),
    ):
        app._on_crispasr_result(1, text, 70, "ja", 3072, history_text, replaces_previous_split)
    app._asr_queue.put(None)
    app._asr_loop()
    app._translation_queue.put(None)
    app._translation_loop()

    assert seen == [
        (text, context) for text, context in (
            ("前の文。", ""), ("途中です", "前の文。"), ("固まった文。続きです？", "前の文。"),
            (final_text, "前の文。\n固まった文。"),
            ("別の発話です。", f"前の文。\n{final_text}"),
        ) for _ in range(3)
    ]
    assert store.snapshot() == ("前の文。", final_text, "別の発話です。")
    assert [call.args[1] for call in app._translator.record_source.call_args_list] == [1, 3, 4, 5]


def test_recognition_to_real_overlay_and_subtitle(pipeline, qt):
    app = pipeline
    overlay, subtitle = SubtitleOverlay(), SubtitleWindow()
    app._overlay, app._subwin = overlay, subtitle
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
    finally:
        overlay.close()
        subtitle.close()
        qt.processEvents()


def test_model_switch_keeps_active_client_until_extra_languages_finish(pipeline):
    from copy import deepcopy
    from livetranslate.config.defaults import STARTUP_CONFIG

    app = pipeline
    app._config = deepcopy(STARTUP_CONFIG)
    app._settings_service = None
    old = Mock(last_usage=(0, 0))
    old.translate.return_value = "primary"
    old.with_target_language.return_value.translate.return_value = "extra"
    app._translator = old
    started, release = threading.Event(), threading.Event()

    def translate(*_):
        started.set()
        assert release.wait(5)
        old.close.assert_not_called()
        return "primary"

    old.translate.side_effect = translate
    extra_close_counts = []
    def extra_translate(*_):
        extra_close_counts.append(old.close.call_count)
        return "extra"
    old.with_target_language.return_value.translate.side_effect = extra_translate

    worker = threading.Thread(target=app._translate_segment, args=(1, "日本語", "ja"))
    worker.start()
    try:
        assert started.wait(2)
        app._on_model_changed({"name": "New", "model": "new",
                               "api_base": "http://localhost/v1", "api_key": "none"})
        old.close.assert_not_called()
    finally:
        release.set()
        worker.join(5)
    try:
        assert not worker.is_alive()
        assert extra_close_counts == [0, 0]
        old.close.assert_called_once()
        assert not app._translator._client.is_closed
    finally:
        app._translator.close()

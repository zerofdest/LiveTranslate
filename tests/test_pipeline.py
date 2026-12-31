"""Recognized speech reaches translation and subtitle windows."""
from copy import deepcopy
from decimal import Decimal
import threading
from types import SimpleNamespace
from unittest.mock import Mock

import numpy as np
import pytest

from livetranslate.asr.diagnostics import ASRLogFormatter
from livetranslate.audio.capture import AudioFrame
from livetranslate.config.defaults import OPENAI_PROFILE, STARTUP_CONFIG
from livetranslate.pipeline import controller
from livetranslate.translation import history


@pytest.fixture
def pipeline(monkeypatch):
    monkeypatch.setattr(controller, "AudioCapture", Mock(return_value=Mock(source_revision=1)))
    app = controller.LiveTranslateApp(deepcopy(STARTUP_CONFIG), display=Mock())
    app._asr_generation = 1
    app._accept_asr_results = True
    app._running = True
    app._audio.get_audio.return_value = None
    app._crispasr_audio_revision = 1
    app._asr = Mock()
    app._display.caption_targets = {"en", "zh-hant", "ko"}
    app._target_language = "zh-hant"
    return app


def stub_translator(**fields):
    fields.setdefault("uses_plamo_gateway", False)
    fields.setdefault("uses_local_gateway", fields["uses_plamo_gateway"])
    translator = Mock(last_usage=(0, 0), last_cost=Decimal(0), last_plamo_warnings=(), **fields)
    translator.with_target_language.return_value = Mock(last_usage=(0, 0), last_cost=Decimal(0),
                                                       last_plamo_warnings=())
    return translator


def test_fifo_includes_extra_languages_same_language_and_errors(pipeline):
    app = pipeline
    calls = []
    completed = []
    first_started = threading.Event()
    release_first = threading.Event()
    history = []

    class Translator:
        last_cost = Decimal(0)
        uses_plamo_gateway = uses_local_gateway = False

        def translate(self, text, source, *, remember):
            assert remember
            calls.append((text, "zh-hant"))
            if text == "first":
                first_started.set()
                assert release_first.wait(5)
            self.last_usage = (0, 0) if text == "error" else (2, 3)
            if text == "error":
                raise TimeoutError("test failure")
            history.append(text)
            return text + " final"

        def with_target_language(self, lang):
            def translate(text, source, *, remember):
                calls.append((text, lang))
                return text + " " + lang
            return SimpleNamespace(translate=translate, last_usage=(1, 4), last_cost=Decimal(0))

    app._translator = Translator()
    app._display.update_translation.side_effect = lambda msg, text, elapsed: completed.append(msg)
    worker = threading.Thread(target=app._translation_loop, daemon=True)
    worker.start()
    try:
        app._process_segment_text("first", "ja")
        assert first_started.wait(2)
        app._process_segment_text("same", "zh")
        app._process_segment_text("error", "ja")
        for i in range(25):
            app._process_segment_text(f"next{i}", "ja")
        app._process_segment_text("...", "ja")
        assert app._display.add_message.call_count == 28
        app._display.update_text.assert_not_called()
        assert app._translation_queue.qsize() == 27
        assert calls == [("first", "zh-hant")]
        assert completed == []
        app._display.update_translation.assert_not_called()
    finally:
        release_first.set()
        app._translation_queue.put(None)
        worker.join(5)
    assert not worker.is_alive()
    expected = [("first", lang) for lang in ("zh-hant", "en", "ko")]
    expected += [("error", "zh-hant")]
    expected += [(f"next{i}", lang) for i in range(25) for lang in ("zh-hant", "en", "ko")]
    assert calls == expected
    assert completed == list(range(1, 29))
    rows = app._display.update_text.call_args_list
    assert [row.kwargs["msg_id"] for row in rows] == [1, *range(3, 29)]
    assert all(set(row.kwargs) == {"msg_id"} for row in rows)
    assert rows[0].args[1] == {"ja": "first", "zh-hant": "first final", "": "first final",
                                "en": "first en", "ko": "first ko"}
    assert rows[1].args[1] == {"ja": "error", **dict.fromkeys(("", "zh-hant", "en", "ko"),
                                                            "[error: test failure]")}
    assert app._display.update_translation.call_count == 28
    assert history == ["first"] + [f"next{i}" for i in range(25)]
    assert app._translate_count == 26
    # The hidden same-language result does not generate any extra requests.
    assert app._total_prompt_tokens == 26 * 2 + 52
    assert app._total_completion_tokens == 26 * 3 + 52 * 4



def test_asr_filler_filter_precedes_history_translation_and_subtitles(pipeline):
    app = pipeline
    app._translator = Mock(uses_local_gateway=True)
    for text in ("", "！？", "うん", "「うん。」", "う、ん", "あああ", "あ、あ！", "哈哈哈", "AAA", "111",
                 "あ", "「あ。」", "  あ ？", "嗯", "A!", "1。"):
        app._process_segment_text(text, "ja")
    assert app._translation_queue.empty()
    assert app._asr_count == 0
    app._display.add_message.assert_not_called()
    app._display.update_text.assert_not_called()
    app._translator.record_source.assert_not_called()
    app._translator.translate.assert_not_called()

    accepted = ("あい", "あ、い。", "OK", "うん、そうだね。", "ああ、そう。", "うん、うん", "1+1")
    for number, text in enumerate(accepted, 1):
        app._process_segment_text(text, "ja")
        assert app._translation_queue.get_nowait() == (number, text, "ja", None, None)
    assert app._display.add_message.call_count == len(accepted)


@pytest.mark.parametrize("source,target,extras,hide", [
    ("ja", "ja", {"ja", "en"}, True),
    ("ja", "ja", {"ja", "en"}, False),
    ("zh", "zh-hans", {"zh-hant", "en"}, True),
    ("zh", "zh-hant", {"zh-hans", "en"}, False),
])
def test_passthrough_publishes_subtitles_without_model_readiness(pipeline, source, target, extras, hide):
    app = pipeline
    app._target_language = target
    app._hide_same_language_subtitles = hide
    app._display.caption_targets = extras
    app._translator = Mock(uses_plamo_gateway=True, uses_local_gateway=True)
    app.translation_readiness = Mock()
    app._process_segment_text("Original text", source)
    app._translation_queue.put(None)
    app._translation_loop()

    app.translation_readiness.wait.assert_not_called()
    app._translator.translate.assert_not_called()
    app._translator.with_target_language.assert_not_called()
    app._display.update_translation.assert_called_once_with(1, "", 0)
    if hide:
        app._display.update_text.assert_not_called()
    else:
        app._display.update_text.assert_called_once_with(
            "Original text", {}, msg_id=1, original_only=True)
    app._translator.record_source.assert_called_once_with("Original text", 1)


def test_normal_asr_result_has_its_own_log_prefix(pipeline, caplog):
    with caplog.at_level("INFO", logger="LiveTranslate"):
        pipeline._process_segment_text("いきましょうか。", "ja", 57, 2432)

    vad, result = caplog.records
    formatter = ASRLogFormatter()
    assert "VAD segment" in formatter.format(vad)
    line = formatter.format(result)
    assert "CrispASR [ja]" in line and "いきましょうか。" in line and "LiveTranslate:" not in line


def test_stop_drains_final_asr_translation_and_clears_history(pipeline):
    app = pipeline
    store = history.SourceHistoryStore()
    app._display.caption_targets = None
    app._translator = stub_translator(uses_plamo_gateway=True)
    app._translator.record_source.side_effect = lambda text, segment_id: store.record(segment_id, text)
    pcm = np.ones(320, dtype=np.float32)
    app._audio.get_audio.side_effect = [AudioFrame(-pcm, None, 0), AudioFrame(pcm, None, 1), None]
    def clear():
        expected = [f"segment{i}" for i in range(30)] + ["final"]
        assert store.snapshot() == tuple(expected[-history.MAX_CONTEXT_TURNS:])
        store.clear()
    app._translator.clear_shared_history.side_effect = clear
    app._translator.translate.side_effect = lambda text, source, *, remember: "translated " + text
    engine = app._asr
    engine.finish.side_effect = lambda: app._on_crispasr_result(1, "final", 0, "ja", 320)
    app._asr_thread = threading.Thread(target=app._asr_loop, daemon=True)
    app._translation_thread = threading.Thread(target=app._translation_loop, daemon=True)
    app._asr_thread.start()
    app._translation_thread.start()
    for i in range(30):
        app._on_crispasr_result(1, f"segment{i}", 0, "ja", 640)
    app.stop()
    engine.feed_audio.assert_called_once_with(pcm)
    assert [call.args[1] for call in app._display.update_translation.call_args_list] == [
        *(f"translated segment{i}" for i in range(30)), "translated final"]
    assert app._translator.record_source.call_count == 31
    assert store.snapshot() == ()
    app._translator.clear_shared_history.assert_called_once()
    app._translator.close.assert_called_once()
    assert app._asr_thread is None and app._translation_thread is None
    assert not app._accept_asr_results


def drain_results(app):
    app._asr_queue.put(None)
    app._asr_loop()
    app._translation_queue.put(None)
    app._translation_loop()


@pytest.mark.parametrize("shared", [False, True])
def test_periodic_prefix_is_decided_before_next_translation(pipeline, shared):
    app = pipeline
    # Kanji-only results infer zh. Keep all three targets distinct from both ja and zh.
    app._target_language = "fr"
    app._display.caption_targets = {"en", "fr", "ko"}
    store = history.SourceHistoryStore()
    translator = app._translator = stub_translator(uses_plamo_gateway=shared)
    translator.record_source.side_effect = lambda text, msg_id: store.record(msg_id, text)
    translator.remember_source.side_effect = lambda text: store.record(len(store.snapshot()) + 1, text)
    seen = []
    prefix = "これは日本語の文章を分割するための例、"

    def translate(text, source, *, remember=True):
        if text.startswith(prefix):
            assert source == "ja"
        seen.append((text, store.snapshot()))
        return text + " translated"

    translator.translate.side_effect = translate
    extra = translator.with_target_language.return_value
    extra.translate.side_effect = translate
    extra.last_plamo_warnings = ()
    for reason, text, history_text, defer in (
        ("max speech", "前の文。", "前の文。", False),
        ("periodic", "途中です", "", False),
        ("periodic", "固まった文。続きです？", "固まった文。", True),
        ("silence", "固まった文。続きです？最後です。", "固まった文。続きです？最後です。", False),
        ("periodic", "あ。あ。", "あ。", True),  # Filtered before it can enter history.
        ("periodic", prefix + "さらに続く。", prefix, True),
        ("periodic", "さらに続く。後半。", "さらに続く。", True),
        ("max speech", "後半。", "後半。", False),
        ("periodic", "未確定。保留。", "未確定。", True),  # No further trigger before shutdown.
    ):
        app._on_crispasr_trigger(1, reason)
        app._on_crispasr_result(1, text, 70, "auto", 3072, history_text, defer)
    drain_results(app)
    final = "固まった文。続きです？最後です。"
    committed = ("前の文。", final, prefix, "さらに続く。", "後半。")
    assert store.snapshot() == committed
    assert seen == [
        (text, committed[:count]) for text, count in (
            ("前の文。", 0), ("途中です", 1), ("固まった文。続きです？", 1), (final, 1),
            (prefix + "さらに続く。", 2), ("さらに続く。後半。", 3), ("後半。", 4), ("未確定。保留。", 5),
        ) for _ in range(3)
    ]
    if shared:
        assert [c.args[1] for c in translator.record_source.call_args_list] == [1, 4, 5, 6, 7]
    else:
        assert all(c.kwargs == {"remember": False} for c in translator.translate.call_args_list)
        assert tuple(c.args[0] for c in translator.remember_source.call_args_list) == committed


@pytest.mark.parametrize("shared", [False, True])
@pytest.mark.parametrize("following", ["periodic", "silence", "max speech"])
def test_periodic_repetition_commits_whole_window_once(pipeline, monkeypatch, shared, following):
    import os
    from livetranslate.asr import diagnostics
    from livetranslate.asr.crispasr import _CaptureSession, _PeriodicRequest, _SpeechRound

    app = pipeline
    app._display.caption_targets = set()
    translator = app._translator = stub_translator(uses_local_gateway=shared)
    translator.translate.return_value = "Translation"
    engine = SimpleNamespace(settings=SimpleNamespace(backend="cohere_v2"),
                             on_trigger=app._on_crispasr_trigger, on_result=app._on_crispasr_result)
    session = _CaptureSession(engine, 1)
    audio = np.arange(64000, dtype=np.float32)
    speech = _SpeechRound(list(audio.reshape(-1, 320)), 3200)
    # Run the real native log reader on an isolated pipe, without changing fd 2.
    read_fd, write_fd = os.pipe()
    relay = Mock(port=1, watch=None)
    monkeypatch.setattr(diagnostics, "_stderr_capture", relay)
    monkeypatch.setattr(diagnostics, "os", SimpleNamespace(
        fdopen=os.fdopen, write=lambda fd, data: os.write(write_fd, data)))
    reader = threading.Thread(target=diagnostics.ASRConsole._read, args=(relay, read_fd, "stderr"), daemon=True)
    reader.start()
    beam = b"cohere_v2: repetitive decode at 0.00-2.00 s; replaced by one beam-5 retry\n"
    split = b"cohere_v2: repetitive decode at 0.00-2.00 s; decoded again in 2 parts\n"
    warning = b"cohere_v2: warning: repetitive decode at 0.00-1.00 s not recovered; review this part\n"
    calls = []

    def transcribe(pcm, *, find_sentence_cut=False):
        calls.append(pcm)
        if len(calls) == 1:
            return "Prior. Preview", ("Prior.", 16000)
        if len(calls) == 2:
            os.write(write_fd, {"periodic": beam, "silence": split + warning, "max speech": warning}[following])
            return "Recovered. More", ("Recovered.", 8000)
        return ("Tail", None) if find_sentence_cut else "Tail"

    try:
        os.write(write_fd, beam)  # Stale log from outside this preview.
        for end, reason in [(32000, "periodic"), (48000, "periodic"), (64000, following)]:
            session._run_periodic_asr(SimpleNamespace(transcribe=transcribe),
                                      _PeriodicRequest(speech, end, reason), "en")
    finally:
        os.close(write_fd)
        reader.join(2)
    assert not reader.is_alive()
    assert all("LT-ASR-" not in call.args[0] for call in relay.submit.call_args_list)
    for pcm, (start, end) in zip(calls, [(0, 32000), (16000, 48000), (48000, 64000)], strict=True):
        np.testing.assert_array_equal(pcm, audio[start:end])
    drain_results(app)
    record = translator.record_source if shared else translator.remember_source
    expected = ["Prior.", "Recovered. More"]
    if following != "periodic":
        expected.append("Tail")
    assert [call.args[0] for call in record.call_args_list] == expected
    assert translator.translate.call_count == 3


@pytest.mark.parametrize("reason,commits", [("silence", False), ("periodic", True), ("max speech", True)])
def test_empty_next_inference_resolves_prefix_even_if_translation_failed(pipeline, reason, commits):
    app = pipeline
    app._translator = stub_translator(uses_local_gateway=True)
    app._translator.translate.side_effect = TimeoutError("late")
    app._on_crispasr_result(1, "一区切り。続き。", 30, "ja", 2000, "一区切り。", True)
    app._on_crispasr_trigger(1, reason)
    # No result callback. A subsequent trigger cannot reverse this decision.
    app._on_crispasr_trigger(1, "periodic")
    drain_results(app)
    if commits:
        app._translator.record_source.assert_called_once_with("一区切り。", 1)
    else:
        app._translator.record_source.assert_not_called()
    assert app._display.update_text.call_args.args[1][""] == "[error: late]"


def test_caption_waits_for_all_languages_including_failures(pipeline):
    app = pipeline
    app._translator = stub_translator()
    app._translator.translate.return_value = "主譯文"
    pending, release = threading.Event(), threading.Event()

    def translate_extra(*_, remember):
        if not pending.is_set():
            pending.set()
            raise TimeoutError("timeout")
        assert release.wait(4)
        return "ko"

    app._translator.with_target_language.return_value.translate.side_effect = translate_extra
    app._process_segment_text("原文です", "ja")
    app._translation_queue.put(None)
    worker = threading.Thread(target=app._translation_loop)
    worker.start()
    try:
        assert pending.wait(2)
        app._display.add_message.assert_called_once()
        assert app._display.update_translation.call_args.args[1] == "主譯文"
        app._display.update_text.assert_not_called()
    finally:
        release.set()
        worker.join(5)
    assert not worker.is_alive()
    app._display.update_text.assert_called_once_with("原文です", {
        "ja": "原文です", "zh-hant": "主譯文", "": "主譯文", "en": "[error: timeout]", "ko": "ko",
    }, msg_id=1)


@pytest.mark.parametrize("result", ["", " \t\n", None])
def test_empty_translation_is_visible_in_its_own_slot(pipeline, result):
    app = pipeline
    app._translator = stub_translator()
    app._translator.translate.return_value = result
    app._translator.with_target_language.return_value.translate.side_effect = ["English", result]
    app._process_segment_text("原文です", "ja")
    drain_results(app)
    error = "[error: empty translation]"
    app._display.update_text.assert_called_once_with("原文です", {
        "ja": "原文です", "zh-hant": error, "": error, "en": "English", "ko": error,
    }, msg_id=1)


def test_plamo_fallback_is_an_error_only_for_the_affected_language(pipeline):
    app = pipeline
    tr = app._translator = stub_translator(uses_plamo_gateway=True)
    tr.translate.return_value = "Original"
    tr.last_plamo_warnings = ("PLaMo: empty translation after retry",)
    english = stub_translator()
    english.translate.return_value = "Original"  # A legitimate unchanged translation.
    korean = stub_translator()
    korean.translate.return_value = "부분"
    korean.last_plamo_warnings = ("PLaMo: generation length limit (finish_reason=length)",)
    tr.with_target_language.side_effect = [english, korean]
    app._process_segment_text("Original", "ja")
    drain_results(app)
    error = "[error: PLaMo: empty translation after retry]"
    app._display.update_text.assert_called_once_with("Original", {
        "ja": "Original", "zh-hant": error, "": error, "en": "Original",
        "ko": "부분 [error: PLaMo: generation length limit (finish_reason=length)]",
    }, msg_id=1)


def bind_api_models(app, tmp_path, models, target=None):
    from livetranslate.config.service import SettingsService

    app._configure_crispasr = Mock()
    saved = {"translation_backend": OPENAI_PROFILE, "models": models}
    if target is not None:
        saved["target_language"] = target
    service = SettingsService(app._config, saved, path=tmp_path / "settings.json",
                              glossary_path=tmp_path / "glossary_index.json")
    app.bind_settings(service)
    service.publish_initial()
    return service


def test_model_switch_keeps_active_client_until_extra_languages_finish(pipeline, tmp_path, monkeypatch):
    app = pipeline
    old = stub_translator()
    old.translate.return_value = "primary"
    old.with_target_language.return_value.translate.return_value = "extra"
    base = {"api_base": "http://localhost/v1", "api_key": "none"}
    models = [{**base, "name": "Old", "model": "old"}, {**base, "name": "New", "model": "new"}]
    real_factory = controller.Translator
    monkeypatch.setattr(controller, "Translator", lambda **kwargs:
                        old if kwargs["model"] == "old" else real_factory(**kwargs))
    app._display.caption_targets = {"en", "zh-hant", "ko"}
    service = bind_api_models(app, tmp_path, models, target="zh-hant")
    assert app._translator is old and app._target_language == "zh-hant"
    started, release = threading.Event(), threading.Event()

    def translate(*_, remember):
        started.set()
        assert release.wait(5)
        old.close.assert_not_called()
        return "primary"

    old.translate.side_effect = translate
    extra_close_counts = []
    def extra_translate(*_, remember):
        extra_close_counts.append(old.close.call_count)
        return "extra"
    old.with_target_language.return_value.translate.side_effect = extra_translate

    worker = threading.Thread(target=app._translate_segment, args=(1, "日本語", "ja"))
    worker.start()
    try:
        assert started.wait(2)
        assert service.commit_changes({"active_model": 1})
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


def test_cost_uses_request_prices_including_errors_extras_and_inflight_switch(pipeline, monkeypatch, tmp_path):
    import json
    import httpx
    from livetranslate.translation import translator as tm

    app = pipeline
    app._display.caption_targets = {"de", "fr", "en"}
    base = {"api_base": "https://example.test/v1/", "api_key": ""}
    models = []

    def respond(request):
        models.append(json.loads(request.content)["model"])
        if len(models) == 1:
            # Switch inside the old model's first primary request. The rest of
            # this segment, including extras, must still use that first rate.
            assert service.commit_changes({"active_model": 1})
        elif len(models) == 5:
            raise httpx.ReadTimeout("no usage")
        prompt, completion = {1: (10, 4), 2: (2, 0), 3: (8, 2), 4: (9, 3), 6: (1, 1)}[len(models)]
        usage = {"prompt_tokens": prompt, "completion_tokens": completion}
        if len(models) == 2:
            return httpx.Response(429, json={"error": {"message": "limited"}, "usage": usage})
        choices = [] if len(models) == 6 else [{"message": {"content": "ok"}}]
        return httpx.Response(200, json={"choices": choices, "usage": usage})

    monkeypatch.setattr(tm, "make_api_client", lambda url, *a, **kw: httpx.Client(
        base_url=url, transport=httpx.MockTransport(respond)))
    service = bind_api_models(app, tmp_path, [
        {**base, "name": "A", "model": "a", "input_price": .01, "output_price": 1.2},
        {**base, "name": "B", "model": "b", "input_price": 3.2, "output_price": .005},
    ], target="en")
    try:
        app._translate_segment(1, "第一句", "ja")
        assert app._total_cost == Decimal("0.0000074")
        assert app._display.update_stats.call_args.args[1:] == (1, 20, 6, .0000074)
        app._translate_segment(2, "English", "en")  # Bypass primary and every extra target.
        assert app._total_cost == Decimal("0.0000074")
        assert models == ["a", "a", "a"]
        app._translate_segment(3, "第三句", "ja")  # Primary succeeds; an extra has invalid choices but valid usage.
        assert models == ["a", "a", "a", "b", "b", "b"]
        assert app._total_cost == Decimal("0.000039420")
        assert app._display.update_stats.call_args.args[1:] == (2, 30, 10, .00003942)
    finally:
        app._translator.close()


def test_device_selection_reuses_model_settings_and_switches_once(pipeline, monkeypatch):
    app = pipeline
    app._runtime_settings = {"audio_device": None, "mic_device": None, "asr_language": "ja"}
    native = Mock(side_effect=AssertionError("Unexpected ASR settings rebuild"))
    monkeypatch.setattr(controller.ASRSettings, "from_settings", native)
    app._audio.source_revision = 2
    app._on_settings_changed({**app._runtime_settings, "audio_device": "USB"})
    app._audio.set_devices.assert_called_once_with("USB", None)
    app._asr.start.assert_called_once_with(2)
    # A capture worker can observe the same revision before the settings callback does.
    app._start_crispasr_session()
    app._asr.start.assert_called_once_with(2)
    native.assert_not_called()


def test_device_only_change_still_reports_asr_start_failure(pipeline):
    app = pipeline
    app._runtime_settings = {"audio_device": None, "mic_device": None, "asr_language": "ja"}
    app._warning = Mock()
    app._audio.source_revision = 2
    app._asr.start.side_effect = OSError("Session failed")
    app._on_settings_changed({**app._runtime_settings, "audio_device": "USB"})
    app._warning.assert_called_once()
    assert "Session failed" in app._warning.call_args.args[0]


def test_capture_accepts_new_first_frame_and_drops_old_in_flight_audio(pipeline):
    app = pipeline
    frames = iter([AudioFrame(np.ones(320), None, 2), AudioFrame(np.zeros(320), None, 2)])

    def read(timeout):
        frame = next(frames, None)
        if frame is None:
            app._running = False
        else:
            app._audio.source_revision += 1
        return frame

    app._audio.get_audio.side_effect = read
    app._capture_loop()
    assert app._asr_generation == 3
    app._asr.feed_audio.assert_called_once()
    np.testing.assert_array_equal(app._asr.feed_audio.call_args.args[0], np.ones(320))


def test_trigger_from_new_source_drops_pending_history(pipeline):
    app = pipeline
    app._display = None
    app._translator = stub_translator(uses_local_gateway=True)
    app._process_segment_text("First. Second.", "en", history_text="First.", defer_generation=1)
    app._asr_generation = 2
    app._on_crispasr_trigger(1, "periodic")  # In-flight old model invocation.
    app._on_crispasr_trigger(2, "periodic")
    app._on_crispasr_result(2, "Fresh audio", 12, "en", 320, "")
    drain_results(app)
    assert app._translator.translate.call_count == 2
    app._translator.with_target_language.assert_not_called()
    app._translator.record_source.assert_not_called()


def test_caption_targets_distinguish_disabled_output_from_primary_only(pipeline):
    from livetranslate.desktop.runtime import _Display

    app = pipeline
    events = []
    display = app._display = _Display(lambda event, data: events.append((event, data)))
    translator = app._translator = stub_translator()
    translator.translate.return_value = "早安"
    primary = {"subtitle_mode": {"enabled": True, "obs_enabled": False, "lines": []}}
    disabled = {"subtitle_mode": {"enabled": False, "obs_enabled": False,
                                  "lines": [{"type": "translation", "lang": "fr"}]}}
    display.configure(primary)
    assert display.caption_targets == frozenset()
    app._translate_segment(1, "Morning", "en")

    def disable_captions(*args, **kwargs):
        display.configure(disabled)
        return "晚安"

    translator.translate.side_effect = disable_captions
    app._translate_segment(2, "Good night", "en")
    assert display.caption_targets is None
    app._translate_segment(3, "Later", "en")
    assert [data["id"] for event, data in events if event == "translation"] == [1, 2, 3]
    assert [data["id"] for event, data in events if event == "subtitle"] == [1]
    translator.with_target_language.assert_not_called()


def test_memory_warning_reuses_the_desktop_sample_once(pipeline):
    pipeline._warning = Mock()
    pipeline.log_memory(4095)
    pipeline._warning.assert_not_called()
    pipeline.log_memory(4096)
    pipeline.log_memory(4097)
    pipeline._warning.assert_called_once()
    assert "4096" in pipeline._warning.call_args.args[0]


def test_readiness_error_is_also_a_caption(pipeline):
    app = pipeline
    app._translator = Mock(uses_local_gateway=True)
    app.translation_readiness = Mock()
    app.translation_readiness.wait.return_value = False
    app._process_segment_text("unavailable", "ja")
    drain_results(app)
    app._translator.translate.assert_not_called()
    event = app._display.update_text.call_args
    assert event.kwargs["msg_id"] == 1 and not event.kwargs.get("update")
    assert event.args[1][""] == "[error: Local translation model did not become ready]"
    app._translator.record_source.assert_called_once_with("unavailable", 1)


@pytest.mark.parametrize("text,expected", [
    ("ｶﾀｶﾅ と漢字。", "ja"), ("漢字漢字", "zh"), ("안녕하세요!", "ko"),
    ("مرحبا، بالعالم!", "ar"), ("Γειά σου!", "el"),
    ("bạn Łódź", None), ("今日は☀", None),
])
def test_language_detection(text, expected):
    from livetranslate.asr.language_detection import detect_source_language, language_content
    assert detect_source_language(language_content(text)) == expected


@pytest.mark.parametrize("text,configured,expected", [
    ("「今日は、いい天気ですね！」", "en", "ja"),
    ("繁體中文。", "ja", "zh"),
    ("日本語 English", "fr", "fr"),
    ("Hello world", "auto", "auto"),
    ("漢字のみ", "en", "ja"),
])
def test_asr_source_override_reaches_primary_and_extra(pipeline, text, configured, expected):
    app = pipeline
    app._target_language = "de"
    app._display.caption_targets = {"fr"} if expected != "fr" else {"ko"}
    translator = app._translator = stub_translator()
    translator.translate.return_value = "primary"
    translator.with_target_language.return_value.translate.return_value = "extra"
    app._on_crispasr_result(1, text, 30, configured, 1000, "", False)
    drain_results(app)
    assert app._display.add_message.call_args.args[2:4] == (text, expected)
    translator.translate.assert_called_once_with(text, expected, remember=False)
    translator.with_target_language.return_value.translate.assert_called_once_with(text, expected, remember=True)
    assert app._display.update_text.call_args.args[1][expected] == text


@pytest.mark.parametrize("configured,text,target,extras", [
    ("en", "今日は晴れ。", "ja", {"ja"}),
    ("en", "今天天氣晴朗。", "zh-hant", {"zh-hans"}),
    ("zh", "Good morning", "zh-hans", {"zh-hant"}),
])
def test_asr_source_override_respects_same_language_bypass(pipeline, configured, text, target, extras):
    app = pipeline
    app._target_language = target
    app._display.caption_targets = extras
    app._translator = stub_translator()
    app.translation_readiness = Mock()
    app._on_crispasr_result(1, text, 30, configured, 1000)
    drain_results(app)
    app.translation_readiness.wait.assert_not_called()
    app._translator.translate.assert_not_called()
    app._translator.with_target_language.assert_not_called()
    app._display.update_text.assert_not_called()


def test_detected_source_reverses_configured_same_language_bypass(pipeline):
    app = pipeline
    app._target_language = "en"
    app._display.caption_targets = {"ja"}
    translator = app._translator = stub_translator()
    translator.translate.return_value = "It is sunny today."
    app._on_crispasr_result(1, "今日は晴れ。", 30, "en", 1000)
    drain_results(app)
    translator.translate.assert_called_once_with("今日は晴れ。", "ja", remember=True)
    translator.with_target_language.assert_not_called()
    assert app._display.update_text.call_args.args[1] == {
        "ja": "今日は晴れ。", "en": "It is sunny today.", "": "It is sunny today.",
    }


def test_same_language_switch_applies_without_restart(pipeline):
    from livetranslate.desktop.runtime import _Display
    from livetranslate.config.normalize import startup_values

    app = pipeline
    events = []
    display = _Display(lambda event, data: events.append((event, data)))
    display.configure(startup_values({"subtitle_mode": {
        "enabled": False, "obs_enabled": True, "lines": [
            {"type": "original", "enabled": True},
            {"type": "translation", "lang": "en", "enabled": True},
        ],
    }}))
    app._display = display
    app._target_language = "ja"
    app._translator = stub_translator(uses_local_gateway=True)
    app._runtime_settings = {"hide_same_language_subtitles": True}
    app._configure_crispasr = Mock()
    app._process_segment_text("今日は晴れ。", "en")
    app._translate_segment(*app._translation_queue.get_nowait())
    assert [e for e, _ in events if e == "subtitle"] == []
    app._on_settings_changed({"hide_same_language_subtitles": False})
    app._configure_crispasr.assert_not_called()
    app._process_segment_text("明日は雨です。", "en")
    app._translate_segment(*app._translation_queue.get_nowait())
    assert [data for event, data in events if event == "subtitle"] == [
        {"text": "明日は雨です。", "translations": {}, "id": 2, "original_only": True}
    ]
    assert [data["language"] for event, data in events if event == "message"] == ["ja", "ja"]
    app._translator.translate.assert_not_called()
    app._translator.with_target_language.assert_not_called()
    assert app._translator.record_source.call_count == 2

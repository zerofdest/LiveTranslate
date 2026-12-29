"""Exercise real worker lifetimes with controllable native inference calls."""
from dataclasses import replace
from queue import Queue
import threading
from unittest.mock import Mock

import numpy as np
import pytest

from livetranslate.asr.crispasr import ASRSettings, CrispASREngine
from livetranslate.config.defaults import ASR_VAD_FRAME_SAMPLES as N


@pytest.fixture
def runtime(tmp_path, monkeypatch):
    files = [tmp_path / name for name in ("asr.gguf", "vad.bin", "euphon.gguf")]
    for path in files:
        path.touch()
    cfg = ASRSettings(tmp_path, files[0], files[1], "cohere_v2", "ja", .6, .35, 20,
                      max_speech=.04, min_speech_ms=0, periodic_asr=False, euphon_path=files[2])
    library = Mock()
    library.open_asr.return_value.transcribe.return_value = "recognized"
    library.open_vad.return_value.probability.return_value = .9
    monkeypatch.setattr("livetranslate.asr.crispasr.get_library", lambda _: library)
    status = Queue()
    engine = CrispASREngine(cfg, Mock(), lambda *args: status.put(args), on_trigger=Mock())
    try:
        yield engine, library, status
    finally:
        engine.shutdown()


@pytest.mark.parametrize("fail_old_call", [False, True])
def test_source_change_during_inference_discards_old_queue_and_partial_frames(runtime, fail_old_call):
    engine, library, status = runtime
    asr = library.open_asr.return_value
    vad = library.open_vad.return_value
    entered, release = threading.Event(), threading.Event()
    inference_threads = []

    def transcribe(pcm):
        inference_threads.append(threading.get_ident())
        if len(inference_threads) == 1:
            entered.set()
            assert release.wait(5)
            if fail_old_call:
                raise RuntimeError("old device failure")
            return "obsolete"
        return "current"

    asr.transcribe.side_effect = transcribe
    engine.start(1)
    assert status.get(timeout=3) == (1, True)
    try:
        # Two completed requests, plus an open segment and half a PCM frame.
        engine.feed_audio(np.ones(5*N + N//2, np.float32))
        assert entered.wait(3)
        old = engine._session
        engine.start(2)
        assert old.cancelled.is_set() and not old.ready.is_set()
        assert engine.vad_reading is None
        engine.feed_audio(np.full(2*N, 2, np.float32))
        assert status.get(timeout=3) == (2, True)
        library.open_asr.assert_called_once()
        library.open_vad.assert_called_once()
        asr.close.assert_not_called()
        vad.close.assert_not_called()
        assert vad.reset_stream.call_count == 2
    finally:
        release.set()
    engine.finish()
    assert len(inference_threads) == 2 and len(set(inference_threads)) == 1
    assert [call.args for call in engine.on_trigger.call_args_list] == [(1, "segment"), (2, "segment")]
    np.testing.assert_array_equal(asr.transcribe.call_args.args[0], np.full(2*N, 2, np.float32))
    engine.on_result.assert_called_once()
    assert engine.on_result.call_args.args[:2] == (2, "current")
    assert status.empty()
    asr.close.assert_called_once()
    vad.close.assert_called_once()


def test_many_switches_during_model_load_adopt_latest_source(runtime):
    engine, library, status = runtime
    entered, release = threading.Event(), threading.Event()

    def load(*_):
        entered.set()
        assert release.wait(5)
        return library.open_asr.return_value

    library.open_asr.side_effect = load
    engine.start(0)
    try:
        assert entered.wait(3)
        for generation in range(1, 51):
            engine.start(generation)
    finally:
        release.set()
    assert status.get(timeout=3) == (50, True)
    engine.feed_audio(np.ones(2*N, np.float32))
    engine.finish()
    engine.on_result.assert_called_once()
    assert engine.on_result.call_args.args[0] == 50
    library.open_asr.assert_called_once()
    library.open_vad.assert_called_once()
    assert status.empty()


def test_blocked_asr_can_queue_more_than_64_segments_and_drain_in_order(runtime):
    engine, library, status = runtime
    asr = library.open_asr.return_value
    entered, release = threading.Event(), threading.Event()

    def transcribe(pcm):
        entered.set()
        assert release.wait(5)
        return str(int(pcm[0]))

    asr.transcribe.side_effect = transcribe
    engine.start(1)
    assert status.get(timeout=3) == (1, True)
    try:
        engine.feed_audio(np.repeat(np.arange(100, dtype=np.float32), 2*N))
        assert entered.wait(3)
        session = engine._session
        session.finish()
        engine._workers.vad_thread.join(3)
        assert not engine._workers.vad_thread.is_alive()
        assert not engine.model_failed
        assert session.segments.maxsize == 0
        assert session.segments.qsize() == 100  # 99 pending and the drain sentinel
    finally:
        release.set()
    engine.finish()
    assert [c.args[1] for c in engine.on_result.call_args_list] == [str(i) for i in range(100)]


@pytest.mark.parametrize("endpoint", ["silence", "max speech"])
def test_empty_endpoint_still_resolves_prefix_before_native_call(runtime, endpoint):
    engine, library, status = runtime
    engine.update_runtime_settings(replace(engine.settings, periodic_asr=True, max_speech=2.04))
    events = []
    engine.on_trigger.side_effect = lambda _, reason: events.append(reason)
    engine.on_result.side_effect = lambda *args: events.append(args[5:])

    def transcribe(pcm, *, find_sentence_cut=False):
        events.append("native")
        return ("First. Second.", ("First.", N)) if find_sentence_cut else ""

    library.open_asr.return_value.transcribe.side_effect = transcribe
    probs = [.9] * 100 + ([.1, .1] if endpoint == "silence" else [.9, .9, .9])
    library.open_vad.return_value.probability.side_effect = probs
    engine.start(1)
    assert status.get(timeout=3) == (1, True)
    engine.feed_audio(np.ones(len(probs)*N, np.float32))
    engine.finish()
    assert events == ["periodic", "native", ("First.", True), endpoint, "native"]

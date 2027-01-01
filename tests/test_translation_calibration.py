"""Startup calibration through both real local gateways and a loopback llama stub."""
import json
import threading
from types import SimpleNamespace
from unittest.mock import Mock, patch

import pytest

from livetranslate.assets import PLAMO_MODEL, HYMT_18B_MODELS
from livetranslate.config import settings as store
from livetranslate.config.defaults import STARTUP_CONFIG, PLAMO_PROFILE, HYMT_PROFILE
from livetranslate.config.snapshot import GatewaySettings
from livetranslate.desktop import runtime
from livetranslate.pipeline import controller
from livetranslate.translation.calibration import CONTEXT, SOURCE
from livetranslate.translation.hymt.gateway import HymtService, make_hymt_server
from livetranslate.translation.local.config import (
    LOCAL_BACKEND, HYMT_GATEWAY_PORT_ENV, server_command, translation_limit_ms,
)
from livetranslate.translation.plamo.gateway import PlamoService, make_server
from ._http import completion, llama_server, serving


@pytest.fixture
def setup_runtime(monkeypatch, tmp_path):
    path = tmp_path / "settings.json"
    monkeypatch.setattr(store, "SETTINGS_FILE", path)
    state = dict(pipeline_ready=True, pipeline_failed=False, translation_ready=True, translation_failed=False)
    def dispatch(action, **params):
        if action == "startup_status":
            return state
        assert action == "commit" and not params["restart"]
        return {"revision": params["revision"]}
    ipc = Mock(side_effect=dispatch)
    monkeypatch.setattr(runtime, "managed_request", ipc)

    def create(model=PLAMO_MODEL, port=8089, value=None, backend=LOCAL_BACKEND, *, enabled=True, parallel=1):
        saved = {"translation_backend": backend, "target_language": "ja", "asr_language": "ja",
                 LOCAL_BACKEND: {"model": model, "port": port, "context_turns": 0,
                                 "parallel": parallel, "max_translate_time_enabled": enabled,
                                 "max_translate_time_by_model": {model: value}}}
        return runtime.Runtime(STARTUP_CONFIG, saved, None, None, Mock(), Mock())
    return create, state, path, ipc


def run_calibration(app):
    """Exercise the scheduler and wait for its worker, without starting capture."""
    class InlineThread(threading.Thread):
        start = threading.Thread.run

    with patch.object(app, "_running_revision", 0), patch.object(runtime, "threading", SimpleNamespace(Thread=InlineThread)):
        app._schedule_calibration()


@pytest.mark.parametrize("profile,model,service_class,server", [
    (PLAMO_PROFILE, PLAMO_MODEL, PlamoService, make_server),
    (HYMT_PROFILE, next(iter(HYMT_18B_MODELS)), HymtService, make_hymt_server),
])
def test_calibration_http(setup_runtime, monkeypatch, profile, model, service_class, server):
    create, _, path, _ = setup_runtime
    settings = GatewaySettings.from_settings({"asr_language": "ja", "target_language": "ja",
                                              LOCAL_BACKEND: {"context_turns": 0}}, profile)
    with serving(llama_server()) as backend:
        service = service_class(backend.server_port, model, settings=settings, console_writer=lambda _: None)
        service.history_store.record(1, "private history")
        with serving(server(0, service)) as gateway:
            monkeypatch.setenv(HYMT_GATEWAY_PORT_ENV, str(gateway.server_port))
            app = create(model, gateway.server_port)
            assert translation_limit_ms(app.settings()) is None
            monkeypatch.setattr(controller, "time", SimpleNamespace(
                perf_counter_ns=Mock(side_effect=[100, 333_000_100])))
            run_calibration(app)
            assert translation_limit_ms(app.settings()) == 350
            assert json.loads(path.read_text(encoding="utf8")) == app.settings()
            assert app.settings()["target_language"] == "ja"
            run_calibration(app)
            assert len(backend.requests) == 2
            prompt = backend.requests[0][1]["prompt"]
            assert backend.requests[1][1]["prompt"] == prompt
            assert CONTEXT in prompt and SOURCE in prompt and "private history" not in prompt
            if profile == PLAMO_PROFILE:
                assert "<|plamo:index|>ca<|plamo:item|>ca" in prompt
                assert "<|plamo:val|>zh-hant" in prompt
            else:
                assert "ca translates to ca" in prompt and "繁體中文" in prompt
            assert service.history_store.snapshot() == ("private history",)
            assert not app._needs_calibration()
            app.handle("patch", {"changes": {LOCAL_BACKEND: {"max_translate_time_by_model": {model: None}}}})
            assert app._needs_calibration()
            assert len(backend.requests) == 2


def test_calibration_gates(setup_runtime):
    create, state, path, ipc = setup_runtime
    failed = create()
    failed._startup_failed = True
    for app in (failed, create(enabled=False), create(backend="openai_compatible"), create(value=375)):
        run_calibration(app)
    ipc.assert_not_called()
    state.update(pipeline_failed=True, pipeline_ready=False)
    run_calibration(create())
    assert ipc.call_count == 1 and not path.exists()


@pytest.mark.parametrize("ns,expected", [(350_000_000, 350), (350_000_001, 400), (1, 50)])
def test_round_up(setup_runtime, monkeypatch, ns, expected):
    create, _, _, _ = setup_runtime
    monkeypatch.setattr(controller, "time", SimpleNamespace(perf_counter_ns=Mock(side_effect=[0, ns])))
    translate = Mock(side_effect=["first", "second"])
    monkeypatch.setattr("livetranslate.translation.translator.Translator.translate", translate)
    app = create()
    run_calibration(app)
    assert translate.call_count == 2
    assert translation_limit_ms(app.settings()) == expected


def test_manual_edit_wins(setup_runtime, monkeypatch):
    create, _, _, _ = setup_runtime
    app = create()
    def edit(*args, **kwargs):
        app.handle("patch", {"changes": {LOCAL_BACKEND: {"max_translate_time_by_model": {PLAMO_MODEL: 725}}}})
        return "ok"
    monkeypatch.setattr("livetranslate.translation.translator.Translator.translate", edit)
    run_calibration(app)
    assert translation_limit_ms(app.settings()) == 725


@pytest.mark.parametrize("responses", [[completion("")], [completion("partial", "length")],
                                       [{"status": 500, "error": "failed"}],
                                       [completion(), completion("")],
                                       [completion(), completion("partial", "length")]])
def test_failed_sample_stays_blank(setup_runtime, responses):
    create, _, path, _ = setup_runtime
    with serving(llama_server()) as backend:
        backend.responses.extend(responses)
        service = PlamoService(backend.server_port, PLAMO_MODEL,
                               settings=GatewaySettings.from_settings({}, PLAMO_PROFILE),
                               console_writer=lambda _: None)
        with serving(make_server(0, service)) as gateway:
            app = create(port=gateway.server_port)
            run_calibration(app)
            assert app._needs_calibration() and not path.exists()
            assert len(backend.requests) == len(responses)


def test_start_waits_for_full_pipeline(setup_runtime, monkeypatch):
    from livetranslate.startup import StartupTrace

    _, _, path, ipc = setup_runtime
    app = runtime.Runtime(STARTUP_CONFIG, {LOCAL_BACKEND: {"parallel": 1, "ctx_size": 768}},
                          None, None, Mock(), Mock())
    check = Mock(wraps=app._needs_calibration)
    monkeypatch.setattr(app, "_needs_calibration", check)
    trace = StartupTrace(local_model=True)
    for event in trace.required:
        if event != "Active ASR/VAD session ready":
            trace.mark(event)
    polled, saved = threading.Event(), threading.Event()
    def dispatch(action, **params):
        if action == "startup_status":
            state = trace.status()
            polled.set()
            return state
        return {"revision": params["revision"]}
    ipc.side_effect = dispatch
    app._emit = lambda event, data: saved.set() if event == "settings" else None
    monkeypatch.setattr(controller, "LiveTranslateApp", Mock(return_value=Mock()))
    translate = Mock(return_value="ok")
    monkeypatch.setattr("livetranslate.translation.translator.Translator.translate", translate)
    try:
        app.start()
        assert polled.wait(2)
        translate.assert_not_called()
        trace.mark("Active ASR/VAD session ready")
        assert saved.wait(3)
        assert translate.call_count == 2
        for call in translate.call_args_list:
            assert call.args == (SOURCE, "en")
            assert call.kwargs == {"remember": False, "calibration": True}
        check.assert_called_once()
        stored = json.loads(path.read_text(encoding="utf8"))
        assert translation_limit_ms(stored) > 0
        assert stored[LOCAL_BACKEND]["parallel"] == 1 and stored[LOCAL_BACKEND]["ctx_size"] == 768
    finally:
        app.close()


@pytest.mark.parametrize("enabled,limit", [(True, 375), (False, None)])
def test_start_skips_calibration_when_saved_or_disabled(setup_runtime, monkeypatch, enabled, limit):
    create, _, path, ipc = setup_runtime
    app = create(enabled=enabled, value=limit)
    monkeypatch.setattr(controller, "LiveTranslateApp", Mock(return_value=Mock()))
    try:
        with patch.object(app, "_needs_calibration", wraps=app._needs_calibration) as check:
            app.start()
            check.assert_called_once()
        assert translation_limit_ms(app.settings()) == limit
        assert app._calibration is None
        ipc.assert_not_called()
        assert not path.exists()
    finally:
        app.close()


@pytest.mark.parametrize("parallel,ctx", [(-1, 768), (0, 768), (1, 0), (1, 4096), (2, 768), (4, 768)])
def test_only_enabling_with_one_slot_doubles_context(setup_runtime, parallel, ctx):
    from livetranslate.config.service import SettingsService
    _, _, path, _ = setup_runtime
    saved = {LOCAL_BACKEND: {"parallel": parallel, "ctx_size": ctx, "max_translate_time_enabled": False}}
    service = SettingsService(STARTUP_CONFIG, saved, path=path)
    enable = {LOCAL_BACKEND: {"max_translate_time_enabled": True}}
    result = service.commit_changes(enable)
    assert result and result.restart_required == (parallel == 1)
    expected = (2, ctx * 2) if parallel == 1 else (parallel, ctx)
    stored = json.loads(path.read_text())[LOCAL_BACKEND]
    assert (stored["parallel"], stored["ctx_size"]) == expected
    service = SettingsService(STARTUP_CONFIG, path=path)
    command = server_command(service.snapshot())
    assert command[command.index("--parallel") + 1] == str(expected[0])
    assert command[command.index("--ctx-size") + 1] == str(expected[1])
    assert service.commit_changes(enable)
    assert service.commit_changes({LOCAL_BACKEND: {"max_translate_time_enabled": False}})
    assert server_command(service.snapshot()) == command


def test_enabled_manual_one_slot_survives_edits_and_restart(setup_runtime):
    from livetranslate.config.service import SettingsService
    _, _, path, _ = setup_runtime
    service = SettingsService(STARTUP_CONFIG, {LOCAL_BACKEND: {"max_translate_time_enabled": False,
                                                             "parallel": 1, "ctx_size": 768}}, path=path)
    assert service.commit_changes({LOCAL_BACKEND: {"max_translate_time_enabled": True}})
    assert service.commit_changes({LOCAL_BACKEND: {"parallel": 1}})
    assert service.commit_changes({LOCAL_BACKEND: {"max_translate_time_by_model": {PLAMO_MODEL: 250}}})
    service = SettingsService(STARTUP_CONFIG, path=path)
    command = server_command(service.snapshot())
    assert command[command.index("--parallel") + 1] == "1"
    assert command[command.index("--ctx-size") + 1] == "1536"


def test_separate_quantizations_and_hot_limit(setup_runtime):
    from livetranslate.config.service import SettingsService
    _, _, path, _ = setup_runtime
    one, two = HYMT_18B_MODELS
    service = SettingsService(STARTUP_CONFIG, {LOCAL_BACKEND: {"model": one, "parallel": 4}}, path=path)
    changed = Mock()
    service.settings_changed.connect(changed)
    assert service.commit_changes({LOCAL_BACKEND: {"max_translate_time_enabled": True,
                                                   "max_translate_time_by_model": {one: 450}}})
    assert changed.call_args.args[0]["max_translate_time_ms"] == 450
    assert service.commit_changes({LOCAL_BACKEND: {"model": two}}).restart_required
    assert translation_limit_ms(service.snapshot()) is None
    service = SettingsService(STARTUP_CONFIG, path=path)
    assert service.commit_changes({LOCAL_BACKEND: {"max_translate_time_by_model": {two: 250}}})
    assert translation_limit_ms(service.snapshot()) == 250
    assert service.commit_changes({LOCAL_BACKEND: {"model": one}})
    assert translation_limit_ms(service.snapshot()) == 450
    assert json.loads(path.read_text())[LOCAL_BACKEND]["max_translate_time_by_model"] == {one: 450, two: 250}
    for bad in ({one: -10}, {one: False}, {one: 3.5}, {two: 0}, {"other": 100}, 100):
        assert not service.commit_changes({LOCAL_BACKEND: {"max_translate_time_by_model": bad}})
    assert not service.commit_changes({LOCAL_BACKEND: {"max_translate_time_enabled": 1}})


def test_hot_enable_update_and_error_retains_previous(setup_runtime, monkeypatch):
    create, _, _, _ = setup_runtime
    app = create(enabled=False, parallel=4)
    completed = threading.Event()
    started = threading.Event()
    def status(event, data):
        if event == "configStatus":
            if data.get("calibrating"):
                started.set()
            elif started.is_set():
                completed.set()
    app._emit = status
    monkeypatch.setattr(controller, "LiveTranslateApp", Mock(return_value=Mock()))
    monkeypatch.setattr(controller, "time", SimpleNamespace(perf_counter_ns=Mock(
        side_effect=[0, 101_000_000, 0, 321_000_000, 0, 234_000_000])))
    translate = Mock(side_effect=["first", "second", "first", "updated", "first", ""])
    monkeypatch.setattr("livetranslate.translation.translator.Translator.translate", translate)
    try:
        app.start()
        assert not app.handle("patch", {"changes": {LOCAL_BACKEND: {
            "max_translate_time_enabled": True}}})["restart"]
        assert completed.wait(3)
        assert translation_limit_ms(app.settings()) == 150
        with pytest.raises(ValueError):
            app.handle("updateTranslateTime", {"model": HYMT_18B_MODELS[0]})
        for failed in (False, True):
            completed.clear()
            assert app.handle("updateTranslateTime", {"model": PLAMO_MODEL})
            assert completed.wait(3)
            assert translation_limit_ms(app.settings()) == 350
            assert bool(app.config_status().get("calibrationFailed")) == failed
        assert translate.call_count == 6
        app.handle("patch", {"changes": {LOCAL_BACKEND: {"max_translate_time_enabled": False}}})
        assert translation_limit_ms(app.settings()) is None
        assert app.settings()[LOCAL_BACKEND]["max_translate_time_by_model"][PLAMO_MODEL] == 350
    finally:
        app.close()


def test_manual_update_ignores_old_limit_and_blocks_duplicate(setup_runtime, monkeypatch):
    create, _, _, _ = setup_runtime
    app = create(value=1, parallel=2)
    entered, release, saved = threading.Event(), threading.Event(), threading.Event()
    def slow(*args, **kwargs):
        assert kwargs == {"remember": False, "calibration": True}
        entered.set()
        release.wait(2)
        return "recalibrated"
    monkeypatch.setattr(controller, "LiveTranslateApp", Mock(return_value=Mock()))
    monkeypatch.setattr("livetranslate.translation.translator.Translator.translate", slow)
    app._emit = lambda event, data: saved.set() if event == "settings" else None
    try:
        app.start()
        app.handle("updateTranslateTime", {"model": PLAMO_MODEL})
        assert entered.wait(2)
        with pytest.raises(ValueError):
            app.handle("updateTranslateTime", {"model": PLAMO_MODEL})
        release.set()
        assert saved.wait(2)
        assert translation_limit_ms(app.settings()) >= 50
    finally:
        release.set()
        app.close()


def test_measure_enabled_draft_before_save(setup_runtime, monkeypatch):
    create, _, _, _ = setup_runtime
    app = create(enabled=False, parallel=2, value=200)
    entered, release, completed = threading.Event(), threading.Event(), threading.Event()

    def translate(*args, **kwargs):
        assert kwargs == {"remember": False, "calibration": True}
        entered.set()
        assert release.wait(2)
        return "ok"

    request = Mock(side_effect=translate)
    monkeypatch.setattr(controller, "LiveTranslateApp", Mock(return_value=Mock()))
    monkeypatch.setattr(controller, "time", SimpleNamespace(
        perf_counter_ns=Mock(side_effect=[0, 333_000_000])))
    monkeypatch.setattr("livetranslate.translation.translator.Translator.translate", request)
    app._emit = lambda event, data: (
        completed.set() if event == "configStatus" and entered.is_set()
        and not data.get("calibrating") else None)
    try:
        app.start()
        assert app.handle("updateTranslateTime", {"model": PLAMO_MODEL})
        assert entered.wait(2)
        assert not app.settings()[LOCAL_BACKEND]["max_translate_time_enabled"]
        assert app.settings()[LOCAL_BACKEND]["max_translate_time_by_model"][PLAMO_MODEL] == 200
        # Confirming the draft while the first request is running must reuse the worker.
        result = app.handle("patch", {"changes": {LOCAL_BACKEND: {"max_translate_time_enabled": True}}})
        assert not result["restart"]
        release.set()
        assert completed.wait(3)
        assert translation_limit_ms(app.settings()) == 350
        assert request.call_count == 2
    finally:
        release.set()
        app.close()

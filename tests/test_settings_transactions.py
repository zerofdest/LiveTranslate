"""Settings failures must preserve the running client, file and glossary."""
from copy import deepcopy
import json
import sys
import threading
from unittest.mock import Mock

import httpx
import pytest

from livetranslate import launcher
from livetranslate.config import settings as store
from livetranslate.config.defaults import OPENAI_PROFILE, STARTUP_CONFIG
from livetranslate.config.service import SettingsService
from livetranslate.desktop import runtime, setup
from livetranslate.launch_entry import RESTART_EXIT_CODE
from livetranslate.pipeline import controller
from livetranslate.translation import translator
from livetranslate.translation.local.config import LOCAL_BACKEND


API = {"name": "profile", "model": "test", "api_base": "https://example.org/v1", "api_key": "private-key"}


@pytest.fixture
def profile(tmp_path, monkeypatch):
    path = tmp_path / "settings.json"
    monkeypatch.setattr(store, "SETTINGS_FILE", path)
    monkeypatch.setattr(setup, "SETTINGS_FILE", path)
    monkeypatch.setattr(launcher, "SETTINGS_FILE", path)
    monkeypatch.setattr(launcher, "GLOSSARY_INDEX_FILE", tmp_path / "glossary_index.json")
    monkeypatch.setattr(httpx.Client, "send", Mock(side_effect=AssertionError("Unexpected network request")))
    saved = {"translation_backend": OPENAI_PROFILE, "models": [API]}
    path.write_text(json.dumps(saved))
    return saved, path


def _settings(profile):
    saved, path = profile
    return SettingsService(deepcopy(STARTUP_CONFIG), saved, path=path, glossary_path=launcher.GLOSSARY_INDEX_FILE)


@pytest.mark.parametrize("invalid", [
    {"api_base": "localhost:5000"}, {"api_base": "https:///bad"}, {"api_base": "ftp://host"},
    {"api_base": "https://example.org:65536/v1"}, {"api_base": "https://bad host"},
    {"proxy": "foo"}, {"proxy": "file://proxy"}, {"proxy": "http://:3128"},
    {"proxy": "http://proxy:0"}, {"proxy": "http://host:abc"}, {"proxy": "http://proxy/wrong"},
    {"api_key": "abc\r\ninvalid"}, {"context_turns": "3"}, {"input_price": -1},
    {"output_price": True}, {"input_price": float("nan")}, {"extra_body": {"stream": True}},
    {"overrides": {"temperature": -1}}, {"overrides": {"max_tokens": 1.5}},
])
def test_invalid_profile_rejected_even_if_inactive(profile, invalid):
    svc, path = _settings(profile), profile[1]
    old, disk = svc.snapshot(), path.read_bytes()
    result = svc.commit_changes({"models": [API, {**API, **invalid}], "timeout": 11})
    assert not result and result.error and "private-key" not in result.error
    assert svc.snapshot() == old and svc.revision == 0 and path.read_bytes() == disk


def test_selecting_an_unchecked_saved_profile_validates_before_construction(profile):
    saved, path = profile
    saved["models"].append({**API, "proxy": "file://bad"})
    path.write_text(json.dumps(saved))
    svc = _settings(profile)
    build = Mock()
    svc.bind_translator(build, Mock())
    svc.publish_initial()
    disk = path.read_bytes()
    assert not svc.commit_changes({"active_model": 1})
    assert build.call_count == 1 and svc.revision == 0 and path.read_bytes() == disk


def test_missing_optional_transport_and_constructor_errors_are_pre_save(profile, monkeypatch, caplog):
    svc, path = _settings(profile), profile[1]
    before = path.read_bytes()
    with monkeypatch.context() as m:
        m.setitem(sys.modules, "socksio", None)
        result = svc.commit_changes({"models": [{**API, "proxy": "socks5h://user:pswd@127.0.0.1:8080"}]})
        assert not result and "socksio" in result.error
    make = Mock(side_effect=ValueError("invalid credentials private-key"))
    monkeypatch.setattr(translator, "make_api_client", make)
    result = svc.commit_changes({"models": [{**API, "proxy": "http://127.0.0.1:7890"}]})
    assert not result and "private-key" not in result.error and "private-key" not in caplog.text
    make.assert_called_once()
    assert path.read_bytes() == before and svc.revision == 0


def test_bad_local_parameters_and_first_run_rejection(profile):
    svc = _settings(profile)
    for bad in ({"port": 0}, {"ctx_size": "bad"}, {"n_predict": -3}, {"parallel": -2}, {"cache_ram": False},
                {"context_turns": 30}, {"model_options": {"Hy-MT3-1.8B": {"top_p": 1.5}}}):
        assert not svc.commit_changes({LOCAL_BACKEND: bad})
    assert svc.revision == 0
    profile[1].unlink()
    first = setup.Setup()
    settings = {**first.settings(), "translation_backend": OPENAI_PROFILE, "models": [{**API, "proxy": "bad"}]}
    with pytest.raises(ValueError):
        first.handle("commit", {"baseline": first.settings(), "settings": settings}, Mock())
    assert not first.saved and not profile[1].exists()


def test_single_candidate_on_success_and_save_failure_preserves_both_snapshots(profile, monkeypatch):
    svc, path = _settings(profile), profile[1]
    original = path.read_bytes()
    actual = []
    def build(**kwargs):
        actual.append(translator.Translator(**kwargs))
        return actual[-1]
    monkeypatch.setattr(controller, "AudioCapture", Mock())
    monkeypatch.setattr(controller, "Translator", build)
    app = controller.LiveTranslateApp(deepcopy(STARTUP_CONFIG))
    app._configure_crispasr = Mock()
    app.bind_settings(svc)
    svc.publish_initial()
    before, stored = svc.snapshot(), svc.persisted_snapshot()
    edit = {"models": [{**API, "proxy": "http://127.0.0.1:7890"}], "timeout": 12}
    try:
        with monkeypatch.context() as m:
            m.setattr(store, "atomic_text", Mock(side_effect=OSError("Disk full")))
            assert not svc.commit_changes(edit)
        assert app._translator is actual[0] and not actual[0]._client.is_closed
        assert actual[1]._client.is_closed and svc.persisted_snapshot() == stored and svc.snapshot() == before
        assert path.read_bytes() == original
        assert svc.commit_changes(edit)
        assert len(actual) == 3 and app._translator is actual[2] and actual[0]._client.is_closed
        assert app._translator._timeout == 12 and svc.snapshot() == json.loads(path.read_bytes())
        httpx.Client.send.assert_not_called()
    finally:
        app.stop()


def _runtime(profile, monkeypatch, emit):
    monkeypatch.setattr(controller, "AudioCapture", Mock())
    monkeypatch.setattr(controller.LiveTranslateApp, "_configure_crispasr", Mock())
    monkeypatch.setattr(controller.LiveTranslateApp, "start", Mock())
    app = runtime.Runtime(deepcopy(STARTUP_CONFIG), profile[0], None, None, Mock(), emit)
    app.service._glossary_path = launcher.GLOSSARY_INDEX_FILE
    app.start()
    return app


def test_launcher_delayed_ack_keeps_live_snapshot_until_confirmed(profile, monkeypatch):
    activated = threading.Event()
    def emit(event, payload):
        if event == "configStatus" and payload["running"] == 1:
            activated.set()
    ack = Mock(side_effect=[{"revision": 0}, {"revision": 1}])
    monkeypatch.setattr(runtime, "managed_request", ack)
    app = _runtime(profile, monkeypatch, emit)
    try:
        old = app._pipeline._translator
        result = app.handle("patch", {"changes": {"models": [{**API, "model": "updated"}]}})
        assert result == {"restart": False}
        assert app.config_status() == {"written": 1, "acknowledged": 0, "running": 0, "failed": False}
        assert app._pipeline._translator is old and not old._client.is_closed
        assert json.loads(profile[1].read_bytes())["models"][0]["model"] == "updated"
        assert activated.wait(4)
        assert app.config_status() == {"written": 1, "acknowledged": 1, "running": 1, "failed": False}
        assert old._client.is_closed and app._pipeline._translator._model == "updated"
        assert ack.call_args_list[0] == ack.call_args_list[1]
    finally:
        app.close()


def test_failed_pipeline_requires_explicit_confirm_to_restart(profile, monkeypatch):
    profile[0]["models"] = [{**API, "proxy": "invalid"}]
    ack = Mock(side_effect=lambda action, **kw: {"revision": kw["revision"]})
    monkeypatch.setattr(runtime, "managed_request", ack)
    app = _runtime(profile, monkeypatch, Mock())
    try:
        assert app.config_status()["failed"] and app.config_status()["running"] is None
        assert not app.handle("patch", {"changes": {"overlay_x": 88}})["restart"]
        base = app.settings()
        with pytest.raises(ValueError):
            app.handle("commit", {"baseline": base, "settings": base})
        reply = app.handle("commit", {"baseline": base, "settings": {**base, "models": [API]}})
        assert reply["restart"] and ack.call_args.kwargs["restart"]
        assert app.config_status()["running"] is None
        assert app.close() == RESTART_EXIT_CODE
    finally:
        app.close()


def test_glossary_compile_failure_requires_explicit_choice(profile, monkeypatch):
    terms = profile[1].parent / "terms.txt"
    terms.write_text("term,old\n")
    svc = _settings(profile)
    assert svc.commit_changes({LOCAL_BACKEND: {"glossary_path": str(terms)}}, force_glossary=True)
    old, index = svc.snapshot(), launcher.GLOSSARY_INDEX_FILE
    before = profile[1].read_bytes(), index.read_bytes()
    terms.write_text("bad line")
    draft = {**old, "timeout": 22}
    result = svc.commit_changes(draft, baseline=old, force_glossary=True)
    assert not result and "line 1" in result.glossary_error
    assert svc.snapshot() == old and (profile[1].read_bytes(), index.read_bytes()) == before
    # A missing index at managed startup triggers the same decision.
    index.unlink()
    errors = []
    assert launcher._prepare_committed_local(old, errors=errors) == old
    assert errors and profile[1].read_bytes() == before[0]
    monkeypatch.setattr(runtime, "managed_request", lambda action, **kw: {"revision": kw["revision"]})
    app = _runtime((old, profile[1]), monkeypatch, Mock())
    try:
        result = app.handle("commit", {"baseline": old, "settings": draft})
        assert result["glossaryError"] and not result["restart"]
        terms.write_text("term,repaired\n")
        assert app.handle("commit", {"baseline": old, "settings": draft}) == {"restart": False}
        assert app.settings()["timeout"] == 22
        assert app.settings()[LOCAL_BACKEND]["glossary_revision"] != old[LOCAL_BACKEND]["glossary_revision"]
        terms.write_text("bad line")
        assert app.handle("disableGlossary", {}) == {"restart": False}
        cfg = app.settings()[LOCAL_BACKEND]
        assert not cfg["glossary_enabled"] and not cfg["glossary_revision"] and not cfg["glossary_path"]
        assert terms.read_text() == "bad line"
    finally:
        app.close()


def test_launcher_and_gateways_leave_disabled_glossary_inactive(profile, tmp_path):
    from livetranslate.config.defaults import HYMT_PROFILE, PLAMO_PROFILE
    from livetranslate.config.snapshot import GatewaySettings

    source = tmp_path / "terms.txt"
    source.write_text("a,b\n")
    local = {"glossary_path": str(source), "glossary_enabled": False, "glossary_revision": "old"}
    saved = {LOCAL_BACKEND: local}
    before = profile[1].read_bytes()
    assert launcher._prepare_committed_local(saved) == saved
    assert profile[1].read_bytes() == before and not launcher.GLOSSARY_INDEX_FILE.exists()
    for backend in (PLAMO_PROFILE, HYMT_PROFILE):
        assert GatewaySettings.from_settings(saved, backend).glossary_revision is None


def test_launcher_glossary_repair_preserves_raw_settings_and_rolls_back(profile, monkeypatch):
    path = profile[1]
    source = path.parent / "terms.txt"
    source.write_text("term,new\n")
    index = launcher.GLOSSARY_INDEX_FILE
    index.write_bytes(b"previous index")
    saved = {LOCAL_BACKEND: {"glossary_path": str(source)}, "unrelated": {"keys": [1, 2]}}
    original = deepcopy(saved)
    path.write_text(json.dumps(saved))
    before = path.read_bytes()
    with monkeypatch.context() as m:
        m.setattr(store, "atomic_text", Mock(side_effect=OSError("Disk full")))
        with pytest.raises(OSError, match="persist"):
            launcher._prepare_committed_local(saved)
    assert path.read_bytes() == before and index.read_bytes() == b"previous index"
    assert saved == original
    recovered = launcher._prepare_committed_local(saved)
    assert saved == original and recovered == json.loads(path.read_text())
    assert recovered.keys() == saved.keys() and recovered["unrelated"] == saved["unrelated"]
    assert recovered[LOCAL_BACKEND]["glossary_revision"] and index.read_bytes() != b"previous index"


def test_restart_validation_client_closes_before_ack(profile):
    svc = _settings(profile)
    client, install = Mock(), Mock()
    svc.bind_translator(Mock(return_value=client), install)
    svc.synchronize = Mock(return_value=False)
    language = "ja" if svc.get("ui_lang") != "ja" else "en"
    result = svc.commit_changes({"ui_lang": language})
    assert result and result.restart_required
    svc.synchronize.assert_called_once()
    client.close.assert_called_once()
    svc.activate_pending()
    client.close.assert_called_once()
    install.assert_not_called()


@pytest.mark.parametrize("invalid", ["stale-lang", ["broken"]])
def test_runtime_and_gateway_share_detected_language_for_invalid_ui(profile, invalid, monkeypatch):
    from livetranslate import i18n
    from livetranslate.config.defaults import PLAMO_PROFILE
    from livetranslate.config.normalize import startup_values
    from livetranslate.config.snapshot import GatewaySettings

    monkeypatch.setattr(i18n, "_lang", "zh_TW")
    monkeypatch.setattr(i18n, "_strings", {})
    saved = {**profile[0], "ui_lang": invalid}
    gateway = GatewaySettings.from_settings(startup_values(saved), PLAMO_PROFILE)
    app = runtime.Runtime(STARTUP_CONFIG, saved, None, None, Mock(), Mock())
    try:
        assert app.settings()["ui_lang"] == i18n.get_lang() == "zh_TW"
        assert app.settings()["target_language"] == gateway.target_lang == "zh-hant"
    finally:
        app.close()

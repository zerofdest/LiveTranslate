"""Regression coverage for committed settings and pipeline initialization."""
from copy import deepcopy
import json
from unittest.mock import Mock

import pytest

from livetranslate.asr.local_settings import CRISPASR_SETTINGS
from livetranslate.config import settings as store
from livetranslate.config.defaults import DEFAULT_TARGET_LANGUAGE, STARTUP_CONFIG
from livetranslate.config.service import SettingsService, active_model_for
from livetranslate.pipeline import controller
from livetranslate.translation.glossary import GlossaryIndex
from livetranslate.assets import ASR_DEFAULT, HAAS_ASR_MODEL, PLAMO_8B_MODEL
from livetranslate.translation.local.config import LOCAL_BACKEND


@pytest.fixture
def service(tmp_path, monkeypatch):
    model = {"name": "API", "model": "api", "api_base": "http://localhost/v1", "api_key": "none"}
    saved = {"translation_backend": "openai_compatible", "models": [model, {**model, "name": "PLaMo", "model": "plamo-3-translate-8b"}],
             "active_model": 0, "target_language": "fa", "asr_language": "auto",
             "subtitle_mode": {"window_x": 10, "window_y": 20, "enabled": False, "click_through": False}}
    path = tmp_path / "settings.json"
    path.write_text(json.dumps(saved))
    svc = SettingsService(deepcopy(STARTUP_CONFIG), saved, path=path,
                          glossary_path=tmp_path / "glossary_index.json")
    writes = Mock(wraps=store.atomic_text)
    monkeypatch.setattr(store, "atomic_text", writes)
    return svc, path, writes


def test_model_and_language_fallback_commit_in_one_write(service):
    svc, path, writes = service
    events = []
    svc.committed.connect(lambda old, new, origin: events.append(("commit", new)))
    svc.settings_changed.connect(lambda new: events.append(("runtime", new)))
    installed = Mock()
    svc.bind_translator(Mock(), installed)
    assert svc.commit_changes({"active_model": 1})
    writes.assert_called_once()
    saved = json.loads(path.read_text())
    assert saved["active_model"] == 1
    assert saved["target_language"] == DEFAULT_TARGET_LANGUAGE
    assert svc.snapshot() == saved
    assert [event[0] for event in events] == ["commit", "runtime"]
    assert events[0][1] == saved
    assert events[1][1]["target_language"] == saved["target_language"]
    assert "models" not in events[1][1]  # runtime receives only relevant fields
    assert svc.commit_changes({"active_model": 1})
    writes.assert_called_once()
    assert len(events) == 2
    installed.assert_called_once()


def test_source_language_is_preserved_in_committed_settings(service):
    from livetranslate.config.normalize import startup_values

    svc, path, writes = service
    saved = svc.snapshot()
    saved[CRISPASR_SETTINGS] = {"asr_model": HAAS_ASR_MODEL, "model_path": "custom-models"}
    saved["asr_language"] = "en"
    effective = startup_values(saved)[CRISPASR_SETTINGS]
    assert effective["asr_model"] == HAAS_ASR_MODEL
    assert effective["model_path"] == "custom-models"
    assert "vad_model" not in effective
    restored = SettingsService(deepcopy(STARTUP_CONFIG), saved, path=path)
    assert restored.snapshot()["asr_language"] == "en"

    assert svc.commit_changes({CRISPASR_SETTINGS: {"asr_model": HAAS_ASR_MODEL}}).restart_required
    assert svc.snapshot()["asr_language"] == json.loads(path.read_text())["asr_language"] == "auto"
    writes.assert_called_once()
    assert svc.commit_changes({"asr_language": "zh"})
    assert svc.snapshot()["asr_language"] == json.loads(path.read_text())["asr_language"] == "zh"
    assert writes.call_count == 2
    assert svc.commit_changes({CRISPASR_SETTINGS: {"asr_model": "cohere-transcribe-2"},
                               "asr_language": "en"})
    assert svc.snapshot()["asr_language"] == "en"
    before = path.read_bytes()
    assert not svc.commit_changes({CRISPASR_SETTINGS: {"vad_model": "unknown"}})
    assert "vad_model" not in svc.snapshot()[CRISPASR_SETTINGS]
    assert path.read_bytes() == before


@pytest.mark.parametrize("model, language", [
    (ASR_DEFAULT, "auto"), (HAAS_ASR_MODEL, "ja"), (HAAS_ASR_MODEL, "en"),
    (ASR_DEFAULT, "zh"), (ASR_DEFAULT, "custom"), (HAAS_ASR_MODEL, None),
])
def test_gateway_preserves_source_language(model, language):
    from livetranslate.config.snapshot import GatewaySettings
    from livetranslate.config.defaults import PLAMO_PROFILE

    saved = {CRISPASR_SETTINGS: {"asr_model": model}}
    if language is not None:
        saved["asr_language"] = language
    assert GatewaySettings.from_settings(saved, PLAMO_PROFILE).source_lang == (language or "auto")


def test_startup_uses_current_model_catalog_without_name_or_interval_migration(tmp_path):
    from livetranslate.config.normalize import startup_values

    raw = {CRISPASR_SETTINGS: {"asr_model": "haas-ja-v1.0", "periodic_asr_parameters": {
        "periodic_interval_ms": 2048}}, LOCAL_BACKEND: {"host": "unused", "glossary_revision": "r1"}}
    path = tmp_path / "settings.json"
    store._save_settings(raw, path)
    loaded = store._load_saved_settings(path)
    assert loaded == raw
    effective = startup_values(loaded)
    assert effective[CRISPASR_SETTINGS]["asr_model"] == ASR_DEFAULT
    assert effective[CRISPASR_SETTINGS]["periodic_asr_parameters"]["periodic_interval_ms"] == 2040
    assert "host" not in effective[LOCAL_BACKEND]
    assert effective[LOCAL_BACKEND]["glossary_revision"] == "r1"
    assert loaded == raw == json.loads(path.read_text())


def test_failed_save_does_not_publish_or_mutate(service):
    svc, path, writes = service
    before, disk = svc.snapshot(), path.read_bytes()
    changed, runtime, model = Mock(), Mock(), Mock()
    svc.committed.connect(changed)
    svc.settings_changed.connect(runtime)
    svc.bind_translator(Mock(), model)
    svc.synchronize = persisted = Mock()
    writes.side_effect = PermissionError("read-only")
    assert not svc.commit_changes({"target_language": "ja", "active_model": 1, "ui_lang": "ja"})
    assert svc.snapshot() == before
    assert path.read_bytes() == disk
    writes.assert_called_once()
    for signal in (changed, runtime, model, persisted):
        signal.assert_not_called()


def test_nested_patch_and_draft_merge_without_runtime_churn(service):
    svc, path, writes = service
    runtime, model = Mock(), Mock()
    svc.settings_changed.connect(runtime)
    svc.bind_translator(Mock(), model)
    baseline = svc.snapshot()
    draft = deepcopy(baseline)
    draft["subtitle_mode"]["click_through"] = True
    assert svc.commit_changes({"subtitle_mode": {"window_x": 500}})
    assert svc.commit_changes({"subtitle_mode": {"enabled": True}})
    draft["overlay_x"] = 123
    assert svc.commit_changes(draft, baseline=baseline, origin="panel")
    saved = json.loads(path.read_text())
    assert saved["subtitle_mode"] == {**baseline["subtitle_mode"], "window_x": 500, "window_y": 20,
                                      "enabled": True, "click_through": True}
    assert saved["overlay_x"] == 123
    assert writes.call_count == 3
    runtime.assert_not_called()
    model.assert_not_called()


def test_invalid_settings_never_reach_persistence(service):
    svc, path, writes = service
    before = svc.snapshot()
    assert not svc.commit_changes({"active_model": 99})
    assert not svc.commit_changes({CRISPASR_SETTINGS: {"vad_threshold": .2, "neg_threshold": .7}})
    assert not svc.commit_changes({CRISPASR_SETTINGS: {"vad_min_speech_duration_ms": -1}})
    assert not svc.commit_changes({"subtitle_mode": {"enabled": "true"}})
    assert svc.snapshot() == before
    writes.assert_not_called()


@pytest.mark.parametrize("local_model", [None, PLAMO_8B_MODEL])
def test_startup_constructs_only_committed_translator(monkeypatch, tmp_path, local_model):
    from livetranslate.translation import translator as module

    config = deepcopy(STARTUP_CONFIG)
    model = {"name": "Selected API", "model": "selected", "api_base": "http://localhost/v1",
             "api_key": "none", "context_turns": 5}
    saved = {"models": [model], "target_language": "en", "timeout": 47,
             "translation_backend": LOCAL_BACKEND if local_model else "openai_compatible"}
    if local_model:
        saved[LOCAL_BACKEND] = {"model": local_model}
    svc = SettingsService(config, saved, path=tmp_path / "settings.json")
    client_factory = Mock()
    monkeypatch.setattr(module, "make_api_client", client_factory)
    factory = Mock(wraps=module.Translator)
    monkeypatch.setattr(controller, "Translator", factory)
    monkeypatch.setattr(controller, "AudioCapture", Mock())
    monkeypatch.setattr(controller.LiveTranslateApp, "_configure_crispasr", Mock())
    app = controller.LiveTranslateApp(config)
    app.bind_settings(svc)
    factory.assert_not_called()
    svc.publish_initial()
    svc.publish_initial()
    factory.assert_called_once()
    effective = active_model_for(svc.snapshot())
    assert app._translator._model == effective["model"]
    assert app._translator._target_language == svc.get("target_language")
    assert app._translator._timeout == 47
    if local_model:
        client_factory.assert_not_called()
        assert app._translator.uses_local_gateway
        assert svc.commit_changes({LOCAL_BACKEND: {"context_turns": 7},
                                   "translation_prompts": {"plamo3": "New prompt"}})
        factory.assert_called_once()
    else:
        client_factory.assert_called_once()
        client_factory.return_value.copy.assert_not_called()
        assert app._translator._context_turns == 5


def test_periodic_interval_settings_are_frame_aligned_and_bounded(service):
    from livetranslate.asr.crispasr import ASRSettings
    from livetranslate.config.normalize import startup_values

    for max_speech, interval, expected in [(8, 2048, 2040), (3, 2048, 1500),
                                          (8, 1024, 1020), (8, 1000, 1000),
                                          (8, 1001, 1000), (.020, 2048, 20)]:
        raw = {"periodic_asr": True, "periodic_asr_parameters": {
            "max_speech": max_speech, "periodic_interval_ms": interval,
        }}
        normalized = startup_values({CRISPASR_SETTINGS: raw})[CRISPASR_SETTINGS]
        cfg = ASRSettings.from_settings(normalized, "ja")
        assert cfg.periodic_interval_ms == expected
        assert cfg.max_speech >= .040
        if expected != interval:
            with pytest.raises(ValueError):
                ASRSettings.from_settings(raw, "ja")

    svc, path, _ = service
    saved = svc.snapshot()
    saved[CRISPASR_SETTINGS] = {"periodic_asr": True, "periodic_asr_parameters": {
        "max_speech": 10.0, "periodic_interval_ms": 2048,
    }}
    path.write_text(json.dumps(saved))
    restored = SettingsService(deepcopy(STARTUP_CONFIG), store._load_saved_settings(path), path=path)
    assert restored.get(CRISPASR_SETTINGS)["periodic_asr_parameters"]["periodic_interval_ms"] == 2040
    assert restored.commit_changes({CRISPASR_SETTINGS: {"periodic_asr": True,
        "periodic_asr_parameters": {"periodic_interval_ms": 1020}}})
    assert json.loads(path.read_text())[CRISPASR_SETTINGS]["periodic_asr_parameters"]["periodic_interval_ms"] == 1020
    before = path.read_bytes()
    assert not restored.commit_changes({CRISPASR_SETTINGS: {
        "periodic_asr_parameters": {"periodic_interval_ms": 1001}}})
    assert path.read_bytes() == before


def test_glossary_refresh_and_rollback(service, tmp_path, monkeypatch):
    svc, path, _ = service
    source = tmp_path / "terms.txt"
    source.write_text("a,b\n", encoding="utf-8")
    output = tmp_path / "glossary_index.json"
    changes = {LOCAL_BACKEND: {"glossary_path": str(source)}}
    assert svc.commit_changes(changes, force_glossary=True)
    first = json.loads(path.read_text(encoding="utf-8"))
    assert "glossary_format" not in first[LOCAL_BACKEND]
    assert GlossaryIndex.load(output, first[LOCAL_BACKEND]["glossary_revision"]).match("a") == [
        {"source": "a", "target": "b"}]
    assert not (tmp_path / "glossary.json").exists()
    assert not (tmp_path / "Hy-MT3_glossary.txt").exists()
    original = output.read_bytes()

    source.write_text("a,c\n", encoding="utf-8")
    with monkeypatch.context() as m:
        m.setattr(store, "atomic_text", Mock(side_effect=OSError("Disk full")))
        assert not svc.commit_changes({}, force_glossary=True)
    assert output.read_bytes() == original
    assert svc.snapshot() == json.loads(path.read_text(encoding="utf-8")) == first

    assert svc.commit_changes({}, force_glossary=True)
    second = json.loads(path.read_text(encoding="utf-8"))
    assert GlossaryIndex.load(output, second[LOCAL_BACKEND]["glossary_revision"]).match("a") == [
        {"source": "a", "target": "c"}]
    assert first[LOCAL_BACKEND]["glossary_revision"] != second[LOCAL_BACKEND]["glossary_revision"]

    # Refreshing identical terms must not invalidate the gateway cache or rewrite either file.
    with monkeypatch.context() as m:
        m.setattr("livetranslate.translation.glossary.atomic_bytes", Mock(side_effect=AssertionError))
        m.setattr(store, "_save_settings", Mock(side_effect=AssertionError))
        assert svc.commit_changes({}, force_glossary=True)
    assert svc.snapshot() == second


@pytest.mark.parametrize("original", [None, b"\xff\x00"])
def test_failed_first_glossary_save_restores_exact_index_state(service, tmp_path, monkeypatch, original):
    svc, path, _ = service
    source = tmp_path / "terms.txt"
    source.write_text("a,b\n", encoding="utf-8")
    output = tmp_path / "glossary_index.json"
    if original is not None:
        output.write_bytes(original)
    before = path.read_bytes(), svc.snapshot()
    monkeypatch.setattr(store, "atomic_text", Mock(side_effect=OSError("Disk full")))
    result = svc.commit_changes({LOCAL_BACKEND: {"glossary_path": str(source)}}, force_glossary=True)
    assert not result and not result.glossary_error
    assert (output.read_bytes() if output.exists() else None) == original
    assert (path.read_bytes(), svc.snapshot()) == before


def test_hide_same_language_subtitles_default_persistence_and_live_update(service):
    from livetranslate.config.normalize import startup_values

    svc, path, writes = service
    assert startup_values({})["hide_same_language_subtitles"] is True
    assert startup_values({"hide_same_language_subtitles": "false"})["hide_same_language_subtitles"] is True
    assert svc.snapshot()["hide_same_language_subtitles"] is True
    runtime, model = Mock(), Mock()
    svc.settings_changed.connect(runtime)
    svc.bind_translator(Mock(), model)
    result = svc.commit_changes({"hide_same_language_subtitles": False})
    assert result and not result.restart_required
    assert json.loads(path.read_text())["hide_same_language_subtitles"] is False
    assert runtime.call_args.args[0]["hide_same_language_subtitles"] is False
    model.assert_not_called()
    restored = SettingsService(deepcopy(STARTUP_CONFIG), store._load_saved_settings(path), path=path)
    assert restored.get("hide_same_language_subtitles") is False
    assert not svc.commit_changes({"hide_same_language_subtitles": "false"})
    writes.assert_called_once()


def test_geometry_save_preserves_current_settings_and_drops_unused_keys(service):
    from livetranslate.config.defaults import ASR_LANGUAGE_MODELS_KEY, HAAS_REMINDER_DISMISSED, OPENAI_PROFILE

    svc, path, writes = service
    source = svc.snapshot()
    source.update(ui_lang="zh_TW", asr_language="ja", target_language="zh-hant", panel_x=-345,
                  translation_prompts={OPENAI_PROFILE: "Translate to {target_lang}."})
    source[ASR_LANGUAGE_MODELS_KEY]["ja"] = ASR_DEFAULT
    source[HAAS_REMINDER_DISMISSED] = True
    source[CRISPASR_SETTINGS]["periodic_asr_parameters"]["periodic_interval_ms"] = 1620
    source[LOCAL_BACKEND].update(glossary_path="terms.txt", glossary_prepared_path="terms.txt",
                                 glossary_enabled=True, glossary_revision="test", context_turns=7)
    expected = deepcopy(source)
    source["unused"] = True
    source[CRISPASR_SETTINGS].update(vad_model_path="retired", vad_model="retired")
    source["style"]["unused"] = "retired"
    source[LOCAL_BACKEND]["host"] = "retired"
    path.write_text(json.dumps(source))
    current = SettingsService(deepcopy(STARTUP_CONFIG), path=path)
    writes.assert_not_called()
    assert current.persisted_snapshot() == source
    assert current.commit_changes({"panel_h": 640}, origin="geometry")
    writes.assert_called_once()
    saved = json.loads(path.read_text())
    assert saved == SettingsService(deepcopy(STARTUP_CONFIG), path=path).snapshot()
    assert "unused" not in saved
    assert "vad_model_path" not in saved[CRISPASR_SETTINGS]
    assert "vad_model" not in saved[CRISPASR_SETTINGS]
    assert "unused" not in saved["style"]
    assert "host" not in saved[LOCAL_BACKEND]
    assert saved["panel_h"] == 640
    assert saved["translation_prompts"][OPENAI_PROFILE] == source["translation_prompts"][OPENAI_PROFILE]
    for key in ("ui_lang", "asr_language", "target_language", "models", "panel_x",
                ASR_LANGUAGE_MODELS_KEY, HAAS_REMINDER_DISMISSED, CRISPASR_SETTINGS, LOCAL_BACKEND):
        assert saved[key] == expected[key]


def test_draft_deletion_keeps_concurrent_edits_and_owns_mutable_fields(service):
    svc, path, _ = service
    baseline = svc.snapshot()
    draft = deepcopy(baseline)
    del draft["subtitle_mode"]["window_x"]
    draft["subtitle_mode"]["lines"][0]["font_size"] = 31
    assert svc.commit_changes({"subtitle_mode": {"window_y": 66}})
    assert svc.commit_changes(draft, baseline=baseline)
    draft["subtitle_mode"]["lines"].clear()
    subtitle = svc.get("subtitle_mode")
    assert "window_x" not in subtitle
    assert subtitle["window_y"] == 66 and subtitle["lines"][0]["font_size"] == 31
    assert subtitle == json.loads(path.read_text())["subtitle_mode"]


def test_invalid_subtitle_lines_are_safe_before_and_after_startup():
    from livetranslate.config.defaults import DEFAULT_SUBTITLE_WIN_SETTINGS, PLAMO_PROFILE
    from livetranslate.config.snapshot import GatewaySettings
    from livetranslate.config.normalize import startup_values

    raw = {"subtitle_mode": {"enabled": True, "lines": [None, {"type": "translation", "lang": []}]}}
    assert not GatewaySettings.from_settings(raw, PLAMO_PROFILE).extra_target_langs
    assert startup_values(raw)["subtitle_mode"]["lines"] == DEFAULT_SUBTITLE_WIN_SETTINGS["lines"]


def test_overlay_byte_opacity_survives_startup_without_percent_rounding():
    from livetranslate.config.normalize import startup_values

    for value in range(256):
        style = {"bg_opacity": value, "header_opacity": 255 - value}
        effective = startup_values({"style": style})["style"]
        assert effective["bg_opacity"] == value and effective["header_opacity"] == 255 - value
    style = {"bg_opacity": -1, "header_opacity": 300, "window_opacity": 255}
    effective = startup_values({"style": style})["style"]
    assert (effective["bg_opacity"], effective["header_opacity"], effective["window_opacity"]) == (0, 255, 100)

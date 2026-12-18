"""One model matrix owns catalog, backend routing, launch and sampling contracts."""
from pathlib import Path
import json

import pytest
from livetranslate.translation.local.catalog import (
    MODEL_ASSETS, PLAMO_MODELS, PLAMO_MODEL, HYMT_18B_MODELS, HYMT_7B_MODELS,
)
from livetranslate.translation.local.config import (
    LOCAL_BACKEND, PLAMO_OPTIONS, HY_MT_OPTIONS, SERVER_DEFAULTS,
    local_model_config, sampling_key, sampling_options, selected_model, server_command,
)

HYMT_GROUPS = {"Hy-MT3-1.8B": HYMT_18B_MODELS, "Hy-MT3-7B": HYMT_7B_MODELS}


def config(model, **options):
    return {"translation_backend": LOCAL_BACKEND,
            LOCAL_BACKEND: {"model": model, **options}}


@pytest.mark.parametrize("model", MODEL_ASSETS)
def test_catalog_and_default_launch(model):
    asset = MODEL_ASSETS[model]
    assert asset.filename == model
    assert selected_model({"model": model}) == model
    if model in PLAMO_MODELS:
        size = model.split("-")[3]
        repo = f"pfnet/plamo-3-translate-{size}-GGUF"
    else:
        size = model.split("-")[2]
        repo = f"tencent/Hy-MT3-{size}-GGUF"
    assert asset.url == f"https://huggingface.co/{repo}/resolve/main/{model}?download=true"
    plamo = model in PLAMO_MODELS
    opts = PLAMO_OPTIONS if plamo else HY_MT_OPTIONS
    conf = config(model)
    active = local_model_config(conf)
    cmd = server_command(conf)
    assert sampling_options(model, {}) == opts
    assert Path(cmd[2]).name == model
    assert active["model"] == active["name"] == model
    assert active["prompt_profile"] == ("plamo3" if plamo else "hymt3")
    assert "no_system_role" not in active
    assert "streaming" not in active
    assert active["context_turns"] == 3
    assert active["overrides"] == {"temperature": opts["temperature"], "max_tokens": 64}
    assert ("--jinja" in cmd) == plamo
    assert ("--no-prefill-assistant" in cmd) == plamo
    if not plamo:
        assert cmd[-2:] == ["--alias", model]
        assert cmd[cmd.index("--override-kv")+1] == "tokenizer.ggml.add_bos_token=bool:false"
    else:
        assert all(flag not in cmd for flag in ("--top-p", "--top-k", "--min-p", "--repeat-penalty"))
    for key, value in SERVER_DEFAULTS.items():
        assert cmd[cmd.index("--" + key.replace("_", "-")) + 1] == str(value)


def test_default_model_selection():
    assert selected_model({}) == PLAMO_MODEL
    assert selected_model({"model": "unknown"}) == PLAMO_MODEL


@pytest.mark.parametrize("model", MODEL_ASSETS)
def test_localhost_and_prompt_do_not_change_launch(model):
    baseline = config(model, port=8765)
    expected = server_command(baseline)
    for host in ("0.0.0.0", "::", "192.168.1.20", "localhost", None):
        settings = config(model, port=8765, host=host)
        settings["translation_prompts"] = {"plamo3": "example", "hymt3": "custom"}
        assert server_command(settings) == expected
        assert expected.count("--host") == 1
        assert expected[expected.index("--host")+1] == "127.0.0.1"
        assert local_model_config(settings)["api_base"] == (
            "http://127.0.0.1:8765/" + ("translate" if model in PLAMO_MODELS else "v1"))


def test_plamo_sampling_independent_after_json_roundtrip():
    overrides = {model: {"temperature": i / 10, "top_k": 10+i}
                 for i, model in enumerate(PLAMO_MODELS, 1)}
    saved = json.loads(json.dumps(overrides))
    for model, opts in overrides.items():
        assert sampling_key(model) == model
        assert sampling_options(model, saved) == {**PLAMO_OPTIONS, **opts}
        others = {key: value for key, value in saved.items() if key != model}
        assert sampling_options(model, others) == PLAMO_OPTIONS
        conf = config(model, model_options=saved, parallel=4, ctx_size=2048,
                      n_predict=512, context_turns=7)
        cmd = server_command(conf)
        for flag, value in (("--parallel", 4), ("--ctx-size", 2048),
                            ("--n-predict", 512), ("--temp", opts["temperature"]),
                            ("--top-k", opts["top_k"])):
            assert cmd[cmd.index(flag)+1] == str(value)
        assert local_model_config(conf)["context_turns"] == 7
        assert local_model_config(conf)["overrides"] == {
            "temperature": opts["temperature"], "max_tokens": 512}


def test_hymt_quantizations_share_size_settings_not_other_sizes():
    saved = {"Hy-MT3-1.8B": {"temperature": 0.2, "top_p": 0.8, "top_k": None},
             "Hy-MT3-7B": {"temperature": 0.9, "top_k": 40, "no_prefill_assistant": True}}
    for group, models in HYMT_GROUPS.items():
        for model in models:
            assert sampling_key(model) == group
            assert sampling_options(model, {model: {"temperature": .1}}) == HY_MT_OPTIONS
            opts = {**HY_MT_OPTIONS, **saved[group]}
            assert sampling_options(model, saved) == opts
            conf = config(model, model_options=saved, n_predict=512)
            cmd = server_command(conf)
            assert cmd[cmd.index("--temp")+1] == str(opts["temperature"])
            assert cmd[cmd.index("--top-p")+1] == str(opts["top_p"])
            assert ("--top-k" in cmd) == (opts["top_k"] is not None)
            assert ("--no-prefill-assistant" in cmd) == opts["no_prefill_assistant"]
            assert local_model_config(conf)["overrides"] == {
                "temperature": opts["temperature"], "max_tokens": 512}


@pytest.mark.parametrize("parallel", [-1, 1, 2, 8])
def test_parallel_slots(parallel):
    cmd = server_command(config(PLAMO_MODEL, parallel=parallel))
    assert cmd[cmd.index("--parallel")+1] == str(parallel)

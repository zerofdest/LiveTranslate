"""First-run gate and pinned automatic setup selection."""
import json
from unittest.mock import Mock

import pytest

from livetranslate.paths import MODEL_DIR
from livetranslate.config.first_run import Hardware, build_plan, detect_hardware, parse_cuda_version


@pytest.mark.parametrize("header,expected", [
    ("Driver Version: 999.0 CUDA Version: 13.5", (13, 5)),
    ("CUDA UMD Version                    : 13.10", (13, 10)),
    ("CUDA Version: N/A", None),
])
def test_cuda_version_parser(header, expected):
    assert parse_cuda_version(header) == expected


def test_detect_gpu_uses_query_and_falls_back_to_umd(monkeypatch):
    from livetranslate.config import first_run
    probe = Mock(side_effect=["CUDA Version: N/A", "CUDA UMD Version : 13.4", "8192\n"])
    monkeypatch.setattr(first_run, "_smi", probe)
    from livetranslate.config.gpu_probe import Adapter, NVIDIA_VENDOR
    monkeypatch.setattr(first_run, "enumerate_adapters", lambda: [Adapter("NVIDIA", NVIDIA_VENDOR, 1, 8192*1024**2)])
    assert detect_hardware() == Hardware((13, 4), 8192)
    assert probe.call_args_list[-1].args == (
        "--id=0", "--query-gpu=memory.total", "--format=csv,noheader,nounits")


def test_old_driver_is_detected_before_memory_query(monkeypatch):
    from livetranslate.config import first_run
    probe = Mock(return_value="CUDA Version: 12.3")
    monkeypatch.setattr(first_run, "_smi", probe)
    from livetranslate.config.gpu_probe import Adapter, NVIDIA_VENDOR
    monkeypatch.setattr(first_run, "enumerate_adapters", lambda: [Adapter("NVIDIA", NVIDIA_VENDOR, 1, 8192*1024**2)])
    assert detect_hardware() == Hardware((12, 3), 0)
    probe.assert_called_once_with()


# Driver compatibility and memory thresholds are independent in build_plan.
@pytest.mark.parametrize("version,choice,memory,crisp,llama,asr,plamo", [
    ((13, 10), None, 8192, "cuda13", "cuda-13.5", "cohere-transcribe-2", "2b"),
    ((13, 5), None, 8191, "cuda13", "cuda-13.5", "cohere-transcribe-2-nano", "2b"),
    ((13, 4), "13.5", 4096, "cuda13", "cuda-13.5", "cohere-transcribe-2-nano", "2b"),
    ((13, 0), "13.5", 4095, "cuda13", "cuda-13.5", "cohere-transcribe-2-nano", "0.8b"),
    ((12, 9), None, 8192, "cuda", "cuda-12.4", "cohere-transcribe-2", "2b"),
    ((12, 4), None, 4095, "cuda126", "cuda-12.4", "cohere-transcribe-2-nano", "0.8b"),
    (None, None, 2049, "vulkan", "vulkan", "cohere-transcribe-2-nano", "0.8b"),
    (None, None, 8192, "vulkan", "vulkan", "cohere-transcribe-2", "2b"),
])
def test_plan_matrix(version, choice, memory, crisp, llama, asr, plamo):
    hardware = Hardware(version, memory)
    assert hardware.needs_cuda_warning == (choice is not None)
    plan = build_plan(hardware, "multilingual")
    filenames = [item.asset.filename for item in plan.targets]
    assert filenames[0] == (f"crispasr-windows-x86_64-{crisp}.zip" if crisp == "cuda13" else f"libcrispasr-windows-x86_64-{crisp}.tar.gz")
    assert filenames[1].startswith("llama-") and filenames[1].endswith(f"-bin-win-{llama}-x64.zip")
    if version:
        assert filenames[2] == f"cudart-llama-bin-win-{llama}-x64.zip"
        assert plan.llama[1].directory == plan.llama[0].directory
    else:
        assert len(plan.llama) == 1
    assert [item.asset.filename for item in plan.models] == [
        f"{asr}-q8_0.gguf", f"plamo-3-translate-{plamo}-Q4_K_M.gguf",
        "ggml-silero-v6.3.0.bin", "euphon-vad-r-q8_0.gguf",
    ]
    assert all(item.asset.sha256 for item in plan.targets)
    assert all(target.directory == MODEL_DIR for target in plan.models)
    patch = plan.settings_patch()
    assert patch["translation_backend"] == "llama_cpp_local"
    assert patch["crispasr_local"]["asr_model"] == asr
    assert patch["crispasr_local"]["model_path"] == ""
    assert "vad_model_path" not in patch["crispasr_local"]
    assert patch["llama_cpp_local"]["model"] == plan.models[1].asset.filename


def test_invalid_hardware_or_missing_mode():
    with pytest.raises(ValueError):
        build_plan(Hardware((12, 3), 8192))
    with pytest.raises(ValueError):
        build_plan(Hardware((13, 4), 8192), None)
    with pytest.raises(ValueError):
        build_plan(Hardware((13, 5), 0))


def test_no_settings_cancel_bypasses_normal_startup(tmp_path, monkeypatch):
    from livetranslate import launcher
    from livetranslate.config import normalize
    path = tmp_path / "user_settings.json"
    monkeypatch.setattr(launcher, "SETTINGS_FILE", path)
    monkeypatch.setattr(launcher.shutil, "which", lambda _: None)
    monkeypatch.setattr(launcher, "_load_saved_settings", Mock(side_effect=AssertionError("disk normalization")))
    monkeypatch.setattr(normalize, "startup_values", Mock(side_effect=AssertionError("runtime normalization")))
    setup = Mock(return_value=0)
    monkeypatch.setattr(launcher.subprocess, "call", setup)
    monkeypatch.setattr(launcher.subprocess, "Popen", Mock(side_effect=AssertionError("normal GUI/tab process")))
    assert launcher._launch(None) == 0
    assert setup.call_args.args[0][-3:] == ["-m", "livetranslate", "--first-run"]
    assert not path.exists()


def test_successful_setup_reloads_then_normalizes(tmp_path, monkeypatch):
    from livetranslate import launcher
    from livetranslate.config import normalize
    path = tmp_path / "user_settings.json"
    monkeypatch.setattr(launcher, "SETTINGS_FILE", path)
    monkeypatch.setattr(launcher.shutil, "which", lambda _: None)
    saved = {"translation_backend": "openai_compatible"}
    def setup(*args, **kwargs):
        path.write_text(json.dumps(saved))
        return launcher.RESTART_EXIT_CODE
    monkeypatch.setattr(launcher.subprocess, "call", setup)
    normal = Mock(side_effect=RuntimeError("normal startup reached"))
    monkeypatch.setattr(normalize, "startup_values", normal)
    with pytest.raises(RuntimeError, match="normal startup reached"):
        launcher._launch(None)
    normal.assert_called_once_with(saved)


@pytest.mark.parametrize("memory", [0, 2048])
def test_vulkan_threshold(memory):
    with pytest.raises(ValueError):
        build_plan(Hardware(None, memory))


def test_non_nvidia_detection_verifies_discrete_and_compute(monkeypatch):
    from livetranslate.config import first_run
    from livetranslate.config.gpu_probe import Adapter
    mib = 1024**2
    monkeypatch.setattr(first_run, "enumerate_adapters", lambda: [
        Adapter("AMD iGPU (reserved UMA)", 0x1002, 1, 16384*mib),
        Adapter("Intel Arc", 0x8086, 2, 4096*mib),
        Adapter("AMD discrete", 0x1002, 3, 8192*mib),
    ])
    monkeypatch.setattr(first_run, "vulkan_discrete_devices",
                        lambda: {(0x8086, 2), (0x1002, 3)})
    monkeypatch.setattr(first_run, "_smi", Mock(side_effect=AssertionError("No NVIDIA card")))
    assert detect_hardware() == Hardware(None, 8192, "AMD discrete")


@pytest.mark.parametrize("adapters,eligible", [
    ([], set()),
    ([(0x1002, 1, 2048)], {(0x1002, 1)}),
    ([(0x1002, 1, 4096)], set()),  # iGPU or no Vulkan compute device
])
def test_no_eligible_non_nvidia_gpu(monkeypatch, adapters, eligible):
    from livetranslate.config import first_run
    from livetranslate.config.gpu_probe import Adapter
    monkeypatch.setattr(first_run, "enumerate_adapters", lambda: [
        Adapter("Adapter", vendor, device, memory*1024**2)
        for vendor, device, memory in adapters
    ])
    monkeypatch.setattr(first_run, "vulkan_discrete_devices", lambda: eligible)
    monkeypatch.setattr(first_run, "_smi", Mock(side_effect=AssertionError("No NVIDIA card")))
    with pytest.raises(first_run.UnsupportedHardware):
        detect_hardware()


def test_mixed_gpu_keeps_nvidia_cuda_branch(monkeypatch):
    from livetranslate.config import first_run
    from livetranslate.config.gpu_probe import Adapter, NVIDIA_VENDOR
    monkeypatch.setattr(first_run, "enumerate_adapters", lambda: [
        Adapter("AMD", 0x1002, 1, 16*1024**3),
        Adapter("NVIDIA", NVIDIA_VENDOR, 2, 8*1024**3),
    ])
    monkeypatch.setattr(first_run, "_detect_nvidia", lambda: Hardware((13, 5), 8192))
    monkeypatch.setattr(first_run, "vulkan_discrete_devices", Mock(side_effect=AssertionError("NVIDIA preferred")))
    assert detect_hardware() == Hardware((13, 5), 8192)


@pytest.mark.parametrize("version", [(12, 4), (12, 5), (12, 6), (12, 7), (12, 8), (12, 9)])
def test_cuda12_package_boundary(version):
    plan = build_plan(Hardware(version, 4096))
    assert plan.targets[0].asset.filename.endswith("-cuda126.tar.gz" if version < (12, 8) else "-cuda.tar.gz")


@pytest.mark.parametrize("minor", range(6))
def test_cuda13_auto_selection(minor):
    hw = Hardware((13, minor), 8192)
    assert hw.needs_cuda_warning == (minor < 5)
    crisp, llama = build_plan(hw).targets[:2]
    assert crisp.asset.filename.endswith("-cuda13.zip")
    assert llama.asset.filename.endswith("-cuda-13.5-x64.zip")


@pytest.mark.parametrize("cuda", [None, (12, 7), (13, 3)])
@pytest.mark.parametrize("memory", [3072, 8191, 8192, 16384])
def test_language_modes(cuda, memory):
    from livetranslate.assets import HAAS_ASR_MODEL, ASR_DEFAULT, NANO_ASR_MODEL
    hw = Hardware(cuda, memory)
    ja = build_plan(hw, "japanese")
    multi = build_plan(hw, "multilingual")
    assert ja.asr_model == HAAS_ASR_MODEL
    assert ja.settings_patch()["asr_language"] == "ja"
    assert ja.models[0].asset.filename.startswith(HAAS_ASR_MODEL)
    assert ja.translation_model == multi.translation_model
    expected = ASR_DEFAULT if memory >= 8192 else NANO_ASR_MODEL
    assert multi.asr_model == expected
    assert multi.settings_patch()["asr_language_models"] == {"ja": HAAS_ASR_MODEL, "other": expected}


@pytest.mark.parametrize("mode,model,language", [
    ("japanese", "haas-ja-v1.5", "ja"),
    ("multilingual", "cohere-transcribe-2-nano", "auto"),
])
def test_committed_setup_defaults(tmp_path, monkeypatch, mode, model, language):
    from livetranslate.config import settings as store, first_run
    from livetranslate.desktop import setup
    path = tmp_path / "settings.json"
    for module in (store, setup):
        monkeypatch.setattr(module, "SETTINGS_FILE", path)
    for key in ("CRISPASR_DIR", "LLAMA_DIR", "MODEL_DIR"):
        monkeypatch.setattr(first_run, key, tmp_path)
    wizard = setup.Setup()
    wizard.hardware = Hardware((13, 2), 4096)
    downloads = Mock()
    with pytest.raises(ValueError):
        wizard.handle("install", {}, downloads)
    downloads.quick_install.assert_not_called()
    assert wizard.handle("install", {"mode": mode}, downloads)["restart"]
    assert downloads.quick_install.call_args.args[-1] == 4
    saved = json.loads(path.read_text("utf-8"))
    assert saved["crispasr_local"]["asr_model"] == model
    assert saved["asr_language"] == language
    if mode == "multilingual":
        assert saved["asr_language_models"]["other"] == model


def test_setup_detect_returns_hardware_only(monkeypatch):
    from livetranslate.desktop import setup

    hardware = Hardware((13, 4), 8192, "NVIDIA")
    monkeypatch.setattr(setup, "detect_hardware", lambda: hardware)
    assert setup.Setup().handle("detect", {}, Mock()) == {
        "cuda": "13.4", "memory": 8192, "name": "NVIDIA",
        "cudaWarning": True, "unsupported": False,
    }

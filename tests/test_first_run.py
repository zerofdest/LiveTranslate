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


# Package selection depends on the driver, not the model memory tier.
@pytest.mark.parametrize("version,crisp,llama,warning", [
    (None, "vulkan", "vulkan", False),
    *[((12, minor), "cuda126", "cuda-12.4", False) for minor in range(4, 8)],
    *[((12, minor), "cuda", "cuda-12.4", False) for minor in (8, 9)],
    *[((13, minor), "cuda13", "cuda-13.5", True) for minor in range(5)],
    *[((13, minor), "cuda13", "cuda-13.5", False) for minor in (5, 10)],
])
def test_driver_packages(version, crisp, llama, warning):
    hardware = Hardware(version, 8192)
    assert hardware.needs_cuda_warning is warning
    plan = build_plan(hardware, "multilingual")
    filenames = [item.asset.filename for item in plan.targets]
    assert filenames[0] == (f"crispasr-windows-x86_64-{crisp}.zip" if crisp == "cuda13" else f"libcrispasr-windows-x86_64-{crisp}.tar.gz")
    assert filenames[1].startswith("llama-") and filenames[1].endswith(f"-bin-win-{llama}-x64.zip")
    if version:
        assert filenames[2] == f"cudart-llama-bin-win-{llama}-x64.zip"
        assert plan.llama[1].directory == plan.llama[0].directory
    else:
        assert len(plan.llama) == 1
    assert all(item.asset.sha256 for item in plan.targets)


@pytest.mark.parametrize("cuda,memory,asr,plamo", [
    (None, 2049, "cohere-transcribe-2-nano", "0.8b"),
    ((12, 7), 3072, "cohere-transcribe-2-nano", "0.8b"),
    ((13, 0), 4095, "cohere-transcribe-2-nano", "0.8b"),
    ((13, 4), 4096, "cohere-transcribe-2-nano", "2b"),
    ((13, 5), 8191, "cohere-transcribe-2-nano", "2b"),
    (None, 8192, "cohere-transcribe-2", "2b"),
    ((13, 3), 16384, "cohere-transcribe-2", "2b"),
])
def test_language_modes_and_memory_tiers(cuda, memory, asr, plamo):
    from livetranslate.assets import HAAS_ASR_MODEL

    hardware = Hardware(cuda, memory)
    plan = build_plan(hardware, "multilingual")
    ja = build_plan(hardware, "japanese")
    assert ja.asr_model == HAAS_ASR_MODEL
    assert ja.settings_patch()["asr_language"] == "ja"
    assert ja.models[0].asset.filename.startswith(HAAS_ASR_MODEL)
    assert ja.translation_model == plan.translation_model
    assert [item.asset.filename for item in plan.models] == [
        f"{asr}-q8_0.gguf", f"plamo-3-translate-{plamo}-Q4_K_M.gguf",
        "ggml-silero-v6.3.0.bin", "euphon-vad-r-q8_0.gguf",
    ]
    assert all(target.directory == MODEL_DIR for target in plan.models)
    patch = plan.settings_patch()
    assert patch["translation_backend"] == "llama_cpp_local"
    assert patch["crispasr_local"]["asr_model"] == plan.asr_model == asr
    assert patch["asr_language_models"] == {"ja": HAAS_ASR_MODEL, "other": asr}
    assert patch["crispasr_local"]["model_path"] == ""
    assert "vad_model_path" not in patch["crispasr_local"]
    assert patch["llama_cpp_local"]["model"] == plan.models[1].asset.filename


def test_invalid_hardware_or_missing_mode():
    with pytest.raises(ValueError):
        build_plan(Hardware((12, 3), 8192), "multilingual")
    with pytest.raises(ValueError):
        build_plan(Hardware((13, 4), 8192), None)
    with pytest.raises(ValueError):
        build_plan(Hardware((13, 5), 0), "multilingual")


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
        build_plan(Hardware(None, memory), "multilingual")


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


def test_setup_detect_returns_hardware_only(monkeypatch):
    from livetranslate.desktop import setup

    hardware = Hardware((13, 4), 8192, "NVIDIA")
    monkeypatch.setattr(setup, "detect_hardware", lambda: hardware)
    assert setup.Setup().handle("detect", {}, Mock()) == {
        "cuda": "13.4", "memory": 8192, "name": "NVIDIA",
        "cudaWarning": True, "unsupported": False,
    }

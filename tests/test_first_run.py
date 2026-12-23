"""First-run gate and pinned automatic setup selection."""
import json
from copy import deepcopy
from unittest.mock import Mock

import pytest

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


@pytest.mark.parametrize("version,choice,crisp,llama", [
    ((13, 10), None, "cuda13.zip", "13.5"),
    ((13, 5), None, "cuda13.zip", "13.5"),
    ((13, 4), "13.5", "cuda13.zip", "13.5"),
    ((13, 0), "12.4", "cuda13.zip", "12.4"),
    ((12, 9), None, "cuda.zip", "12.4"),
    ((12, 4), None, "cuda.zip", "12.4"),
])
@pytest.mark.parametrize("memory,asr,plamo", [
    (8192, "cohere-transcribe-2", "2b"),
    (8191, "cohere-transcribe-2-nano", "2b"),
    (4096, "cohere-transcribe-2-nano", "2b"),
    (4095, "cohere-transcribe-2-nano", "0.8b"),
])
def test_plan_matrix(version, choice, crisp, llama, memory, asr, plamo):
    plan = build_plan(Hardware(version, memory), choice)
    filenames = [item.asset.filename for item in plan.targets]
    assert filenames == [
        f"crispasr-windows-x86_64-{crisp}",
        f"llama-b13141-bin-win-cuda-{llama}-x64.zip",
        f"{asr}-q8_0.gguf",
        f"plamo-3-translate-{plamo}-Q4_K_M.gguf",
        "ggml-silero-v6.3.0.bin",
    ]
    assert plan.targets[0].asset.sha256
    assert plan.targets[1].asset.sha256
    patch = plan.settings_patch()
    assert patch["translation_backend"] == "llama_cpp_local"
    assert patch["crispasr_local"]["asr_model"] == asr
    assert patch["llama_cpp_local"]["model"] == filenames[3]


def test_invalid_hardware_or_missing_compatibility_choice():
    with pytest.raises(ValueError):
        build_plan(Hardware((12, 3), 8192))
    with pytest.raises(ValueError):
        build_plan(Hardware((13, 4), 8192))
    with pytest.raises(ValueError):
        build_plan(Hardware((13, 5), 0))


def test_no_settings_cancel_bypasses_normal_startup(tmp_path, monkeypatch):
    from livetranslate import launcher
    from livetranslate.config import normalize
    path = tmp_path / "user_settings.json"
    monkeypatch.setattr(launcher, "SETTINGS_FILE", path)
    monkeypatch.setattr(launcher, "DATA_DIR", tmp_path)
    monkeypatch.setattr(launcher.shutil, "which", lambda _: None)
    monkeypatch.setattr(launcher, "_load_saved_settings", Mock(side_effect=AssertionError("disk normalization")))
    monkeypatch.setattr(normalize, "startup_values", Mock(side_effect=AssertionError("runtime normalization")))
    setup = Mock(return_value=0)
    monkeypatch.setattr(launcher.subprocess, "call", setup)
    monkeypatch.setattr(launcher.subprocess, "Popen", Mock(side_effect=AssertionError("normal GUI/tab process")))
    assert launcher._launch(None) == 0
    assert setup.call_args.args[0][-1] == "livetranslate.first_run"
    assert not path.exists()


def test_successful_setup_reloads_then_normalizes(tmp_path, monkeypatch):
    from livetranslate import launcher
    from livetranslate.config import normalize
    path = tmp_path / "user_settings.json"
    monkeypatch.setattr(launcher, "SETTINGS_FILE", path)
    monkeypatch.setattr(launcher, "DATA_DIR", tmp_path)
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


@pytest.mark.parametrize("download_outcome", ["cancelled", "error", "ok"])
def test_quick_setup_only_saves_after_download_success(qt, tmp_path, monkeypatch, download_outcome):
    from livetranslate import first_run
    from livetranslate.config import settings
    path = tmp_path / "user_settings.json"
    monkeypatch.setattr(first_run, "SETTINGS_FILE", path)
    monkeypatch.setattr(settings, "SETTINGS_FILE", path)
    monkeypatch.setattr(first_run.SilentMessageBox, "warning", Mock())
    outcomes = iter([("ok", Hardware((13, 5), 4096)), (download_outcome, "test error")])
    monkeypatch.setattr(first_run._SetupTask, "execute", lambda self: next(outcomes))
    result = first_run._quick_setup()
    if download_outcome == "ok":
        assert result == first_run.RESTART_EXIT_CODE
        saved = json.loads(path.read_text())
        assert saved["crispasr_local"]["asr_model"] == "cohere-transcribe-2-nano"
        assert saved["llama_cpp_local"]["model"] == "plamo-3-translate-2b-Q4_K_M.gguf"
    else:
        assert result is None
        assert not path.exists()


def test_unsupported_driver_exits_without_downloads(qt, tmp_path, monkeypatch):
    from livetranslate import first_run
    path = tmp_path / "user_settings.json"
    path.write_text("{}")
    monkeypatch.setattr(first_run, "SETTINGS_FILE", path)
    monkeypatch.setattr(first_run.SilentMessageBox, "warning", Mock())
    probe = Mock(return_value=("ok", Hardware((12, 3), 0)))
    monkeypatch.setattr(first_run._SetupTask, "execute", probe)
    assert first_run._quick_setup() == 0
    probe.assert_called_once()
    assert not path.exists()


def test_setup_task_returns_worker_result(qt):
    from livetranslate.first_run import _SetupTask
    task = _SetupTask(lambda *_: 42, "test")
    assert task.execute() == ("ok", 42)


def test_custom_settings_geometry_cannot_create_file_and_confirm_can(qt, tmp_path, monkeypatch):
    # The normal panel is used but there is no running capture/ASR pipeline.
    from livetranslate.config.defaults import STARTUP_CONFIG
    from livetranslate.config.service import SettingsService
    from livetranslate.ui.settings.panel import ControlPanel
    from livetranslate.ui.settings.crispasr_local import CrispASRLocalSettings
    from livetranslate.ui.settings.translation_local import LocalTranslationSettings
    from livetranslate.translation.local.config import LOCAL_BACKEND
    from livetranslate.ui.message_box import SilentMessageBox

    path = tmp_path / "user_settings.json"
    cfg = deepcopy(STARTUP_CONFIG)
    service = SettingsService(cfg, {}, path=path)
    panel = ControlPanel(cfg, settings_service=service, first_run=True)
    monkeypatch.setattr(CrispASRLocalSettings, "check_for_confirmation",
                        lambda self: self.confirmation_checked.emit(True))
    monkeypatch.setattr(LocalTranslationSettings, "check_for_confirmation",
                        lambda self: self.confirmation_checked.emit(True))
    monkeypatch.setattr(SilentMessageBox, "warning", Mock())
    confirmed = Mock()
    panel.setup_confirmed.connect(confirmed)
    try:
        panel.show()
        qt.processEvents()
        panel._pending_geometry = (100, 100, 500)
        panel._save_window_geometry()
        assert not path.exists()
        panel.close()
        assert not path.exists()
        panel.show()
        assert panel._translation_backend.currentData() == LOCAL_BACKEND
        assert not path.exists()
        panel._confirm_settings()
        confirmed.assert_called_once()
        assert json.loads(path.read_text())["translation_backend"] == LOCAL_BACKEND
    finally:
        panel.close()
        panel.deleteLater()
        qt.processEvents()


@pytest.mark.parametrize("memory,asr,plamo", [
    (2049, "cohere-transcribe-2-nano", "0.8b"),
    (4095, "cohere-transcribe-2-nano", "0.8b"),
    (4096, "cohere-transcribe-2-nano", "2b"),
    (8191, "cohere-transcribe-2-nano", "2b"),
    (8192, "cohere-transcribe-2", "2b"),
    (16384, "cohere-transcribe-2", "2b"),
])
def test_vulkan_plan_matrix(memory, asr, plamo):
    plan = build_plan(Hardware(None, memory, "AMD Radeon"))
    assert not Hardware(None, memory).needs_cuda_choice
    assert [item.asset.filename for item in plan.targets] == [
        "crispasr-windows-x86_64-vulkan.zip",
        "llama-b13141-bin-win-vulkan-x64.zip",
        f"{asr}-q8_0.gguf", f"plamo-3-translate-{plamo}-Q4_K_M.gguf",
        "ggml-silero-v6.3.0.bin",
    ]
    assert all(item.asset.sha256 for item in plan.targets[:2])


@pytest.mark.parametrize("memory", [0, 1024, 2048])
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


def test_detection_failure_falls_directly_to_custom(qt, tmp_path, monkeypatch):
    from livetranslate import first_run
    path = tmp_path / "user_settings.json"
    monkeypatch.setattr(first_run, "SETTINGS_FILE", path)
    monkeypatch.setattr(first_run.SilentMessageBox, "warning", Mock())
    probe = Mock(return_value=("error", "No eligible hardware"))
    monkeypatch.setattr(first_run._SetupTask, "execute", probe)
    assert first_run._quick_setup() is first_run._SetupOutcome.CUSTOM
    probe.assert_called_once()
    assert not path.exists()


def test_vulkan_setup_writes_local_models_after_download(qt, tmp_path, monkeypatch):
    from livetranslate import first_run
    from livetranslate.config import settings
    path = tmp_path / "user_settings.json"
    monkeypatch.setattr(first_run, "SETTINGS_FILE", path)
    monkeypatch.setattr(settings, "SETTINGS_FILE", path)
    choose = Mock(side_effect=AssertionError("No CUDA selection for Vulkan"))
    monkeypatch.setattr(first_run, "_choose", choose)
    outcomes = iter([("ok", Hardware(None, 4096, "Intel Arc")), ("ok", None)])
    monkeypatch.setattr(first_run._SetupTask, "execute", lambda self: next(outcomes))
    assert first_run._quick_setup() == first_run.RESTART_EXIT_CODE
    saved = json.loads(path.read_text())
    assert saved["crispasr_local"]["asr_model"] == "cohere-transcribe-2-nano"
    assert saved["llama_cpp_local"]["model"] == "plamo-3-translate-2b-Q4_K_M.gguf"

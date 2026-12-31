"""Hardware detection and deterministic quick-setup plan."""

from dataclasses import dataclass
from pathlib import Path
import re
import subprocess

from livetranslate.asr.local_settings import CRISPASR_SETTINGS
from livetranslate.config.defaults import ASR_LANGUAGE_MODELS_KEY, DEFAULT_ASR_LANGUAGE_MODELS
from livetranslate.config.gpu_probe import NVIDIA_VENDOR, enumerate_adapters, vulkan_discrete_devices
from livetranslate.paths import CRISPASR_DIR, LLAMA_DIR, MODEL_DIR
from livetranslate.assets import (
    ASR_MODELS, VAD_DEFAULT, VAD_MODELS, Asset, QUICK_RUNTIMES, HAAS_ASR_MODEL, ASR_DEFAULT, NANO_ASR_MODEL,
    MODEL_ASSETS, PLAMO_MODEL, PLAMO_08B_MODEL, LLAMA_CUDA,
)
from livetranslate.translation.local.config import LOCAL_BACKEND


@dataclass(frozen=True)
class Hardware:
    cuda: tuple[int, int] | None
    vram_mib: int | float
    name: str = ""

    @property
    def needs_cuda_warning(self):
        return self.cuda is not None and (13, 0) <= self.cuda < (13, 5)


def parse_cuda_version(output):
    match = re.search(r"\bCUDA(?:\s+UMD)?\s+Version\s*:\s*(\d+)\.(\d+)\b", output, re.I)
    return tuple(map(int, match.groups())) if match else None


def _smi(*args):
    return subprocess.run(
        ["nvidia-smi", *args], check=True, capture_output=True, text=True,
        encoding="utf-8", errors="replace", timeout=10,
        creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0),
    ).stdout


class UnsupportedHardware(ValueError):
    """The first-run quick configuration is not applicable."""


def detect_hardware():
    """Prefer an NVIDIA GPU; otherwise choose the largest eligible Vulkan dGPU."""
    adapters = enumerate_adapters()
    if any(adapter.vendor_id == NVIDIA_VENDOR for adapter in adapters):
        return _detect_nvidia()
    candidates = [adapter for adapter in adapters
                  if adapter.vendor_id != NVIDIA_VENDOR
                  and adapter.dedicated_bytes > 2 * 1024**3]
    if not candidates:
        raise UnsupportedHardware("No non-NVIDIA GPU with more than 2 GiB of dedicated VRAM")
    # A large reserved UMA allocation is not a discrete GPU. Verify that the
    # matching adapter is actually exposed by Vulkan as a discrete compute GPU.
    devices = vulkan_discrete_devices()
    candidates = [adapter for adapter in candidates
                  if (adapter.vendor_id, adapter.device_id) in devices]
    if not candidates:
        raise UnsupportedHardware("No eligible discrete Vulkan compute GPU")
    selected = max(candidates, key=lambda adapter: adapter.dedicated_bytes)
    return Hardware(None, selected.dedicated_bytes / 1024**2, selected.name)


def _detect_nvidia():
    """Use the driver-advertised CUDA version and GPU 0's total VRAM in MiB."""
    version = parse_cuda_version(_smi())
    if version is None:
        version = parse_cuda_version(_smi("-q"))
    if version is None:
        raise ValueError("nvidia-smi did not report CUDA Version or CUDA UMD Version")
    # Older drivers must be rejected even if the memory query is unavailable.
    if version < (12, 4):
        return Hardware(version, 0)
    memory = _smi("--id=0", "--query-gpu=memory.total", "--format=csv,noheader,nounits").strip()
    if not re.fullmatch(r"\d+", memory) or int(memory) <= 0:
        raise ValueError("nvidia-smi did not report GPU 0's total VRAM")
    return Hardware(version, int(memory))


@dataclass(frozen=True)
class InstallTarget:
    asset: Asset
    directory: Path


@dataclass(frozen=True)
class QuickSetupPlan:
    cuda_major: int | None
    crisp: InstallTarget
    llama: tuple[InstallTarget, ...]
    models: tuple[InstallTarget, ...]
    asr_model: str
    translation_model: str

    @property
    def targets(self):
        return (self.crisp, *self.llama, *self.models)

    def settings_patch(self):
        preferences = DEFAULT_ASR_LANGUAGE_MODELS.copy()
        if self.asr_model == NANO_ASR_MODEL:
            preferences["other"] = NANO_ASR_MODEL
        return {
            ASR_LANGUAGE_MODELS_KEY: preferences,
            "asr_language": "ja" if self.asr_model == HAAS_ASR_MODEL else "auto",
            "translation_backend": LOCAL_BACKEND,
            CRISPASR_SETTINGS: {
                "crispasr_path": "",
                "model_path": "",
                "asr_model": self.asr_model,
                "vad_model": VAD_DEFAULT,
            },
            LOCAL_BACKEND: {
                "llama_path": "",
                "model_path": "",
                "model": self.translation_model,
            },
        }


def build_plan(hardware, mode="multilingual"):
    if mode not in ("japanese", "multilingual"):
        raise ValueError("Choose Japanese or multilingual speech recognition")
    if hardware.cuda is None:
        if hardware.vram_mib <= 2048:
            raise UnsupportedHardware("Vulkan quick setup requires more than 2 GiB of dedicated VRAM")
        tier = "vulkan"
    else:
        if hardware.cuda < (12, 4):
            raise ValueError("CUDA 12.4 or newer is required")
        if hardware.vram_mib <= 0:
            raise ValueError("GPU memory is unavailable")
        if hardware.cuda >= (13, 0):
            tier = "cuda13"
        else:
            tier = "cuda128" if hardware.cuda >= (12, 8) else "cuda124"
    crisp, llama = QUICK_RUNTIMES[tier]
    llama_targets = [InstallTarget(llama, LLAMA_DIR)]
    if hardware.cuda is not None:
        # The CUDA build and its redistributable always travel together.
        runtime = next(asset for asset in LLAMA_CUDA
                       if llama.filename.endswith(asset.filename.removeprefix("cudart-llama")))
        llama_targets.append(InstallTarget(runtime, LLAMA_DIR))
    asr_model = ASR_DEFAULT if hardware.vram_mib >= 8 * 1024 else NANO_ASR_MODEL
    if mode == "japanese":
        asr_model = HAAS_ASR_MODEL
    translation_model = PLAMO_MODEL if hardware.vram_mib >= 4 * 1024 else PLAMO_08B_MODEL
    return QuickSetupPlan(
        hardware.cuda[0] if hardware.cuda else None,
        InstallTarget(crisp, CRISPASR_DIR),
        tuple(llama_targets),
        (
            InstallTarget(ASR_MODELS[asr_model], MODEL_DIR),
            InstallTarget(MODEL_ASSETS[translation_model], MODEL_DIR),
            *(InstallTarget(asset, MODEL_DIR) for asset in VAD_MODELS[VAD_DEFAULT]),
        ),
        asr_model, translation_model,
    )

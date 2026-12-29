"""First-run protocol. No ASR/translation worker is launched before commit."""
from contextlib import suppress
from copy import deepcopy

from livetranslate.assets import CRISPASR_FEATURE_VERSION, CRISPASR_VERSION, LLAMA_CUDA
from livetranslate.cuda import resolve_cuda
from livetranslate.config.defaults import STARTUP_CONFIG
from livetranslate.config.first_run import build_plan, detect_hardware
from livetranslate.config.service import SettingsService
from livetranslate.i18n import t
from livetranslate.launch_entry import RESTART_EXIT_CODE
from livetranslate.paths import SETTINGS_FILE, initialize_layout
from livetranslate.translation.local.downloads import partial_path


class Setup:
    def __init__(self, saved=None, repair=None, update_error=None):
        self.repair = repair
        self.update_error = update_error
        self.service = SettingsService(deepcopy(STARTUP_CONFIG), saved or {})
        self.service.initialize_effective()
        self.hardware = None
        self.saved = False

    def settings(self):
        return self.service.snapshot()

    def handle(self, method, params, downloads):
        if self.repair and method != "commit":
            raise ValueError("Only settings confirmation is available during repair")
        if method == "detect":
            self.hardware = hw = detect_hardware()
            return {"cuda": ".".join(map(str, hw.cuda)) if hw.cuda else None, "memory": hw.vram_mib,
                    "name": hw.name, "cudaWarning": hw.needs_cuda_warning,
                    "featureWarning": CRISPASR_VERSION < CRISPASR_FEATURE_VERSION,
                    "unsupported": hw.cuda is not None and hw.cuda < (12, 4)}
        if method not in {"install", "commit"}:
            raise ValueError("Complete initial setup first")
        if self.saved or (not self.repair and SETTINGS_FILE.exists()):
            raise ValueError("Settings already exist")
        if method == "install":
            if self.hardware is None:
                raise ValueError("Detect hardware first")
            plan = build_plan(self.hardware, params.get("mode"))
            targets = [(target.asset, target.directory) for target in plan.targets]
            if not downloads.install(targets, quick=True):
                return {"restart": False, "cancelled": True}
            # llama.cpp distributes the CUDA runtime separately. Reuse a complete toolkit.
            llama, folder = targets[1]
            major, paths = resolve_cuda(folder)
            if "-cuda-" in llama.filename and major is not None and len(paths) != 3:
                runtime = next(asset for asset in LLAMA_CUDA
                               if llama.filename.endswith(asset.filename.removeprefix("cudart-llama")))
                if not downloads.install([(runtime, folder)]):
                    return {"restart": False, "cancelled": True}
            changes, baseline = plan.settings_patch(), None
        else:
            changes, baseline = params["settings"], params["baseline"]
        if not self.repair and SETTINGS_FILE.exists():
            raise ValueError("Settings already exist")
        extra = None
        if method == "commit" and params.get("resetPositions"):
            extra = {"overlay_x": None, "overlay_y": None,
                     "subtitle_mode": {"window_x": None, "window_y": None}}
        result = self.service.commit_changes(changes, baseline=baseline, origin="setup", force_write=True,
                                             force_glossary=method == "commit", extra_changes=extra)
        if result.glossary_error:
            return {"restart": False, "glossaryError": result.glossary_error}
        if not result:
            raise ValueError(result.error or t("settings_save_failed"))
        self.saved = True
        if method == "install":
            for asset, folder in targets:
                if asset.runtime_executable:
                    with suppress(OSError):
                        partial_path(asset, folder).unlink(missing_ok=True)
        return {"restart": True, "warning": None, "settings": self.settings()}

    def close(self):
        return RESTART_EXIT_CODE if self.saved else 0


def main():
    from livetranslate.desktop.host import Desktop
    initialize_layout()
    if SETTINGS_FILE.exists():
        return RESTART_EXIT_CODE
    return Desktop().run(Setup(), setup=True)

"""First-run protocol. No ASR/translation worker is launched before commit."""
from contextlib import suppress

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
        self.service = SettingsService(saved_settings=saved or {})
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
                    "unsupported": hw.cuda is not None and hw.cuda < (12, 4)}
        if method not in {"install", "commit"}:
            raise ValueError("Complete initial setup first")
        if self.saved or (not self.repair and SETTINGS_FILE.exists()):
            raise ValueError("Settings already exist")
        if method == "install":
            if self.hardware is None:
                raise ValueError("Detect hardware first")
            plan = build_plan(self.hardware, params.get("mode"))
            parallel = params.get("parallel", 4)
            if type(parallel) is not int or not 1 <= parallel <= len(plan.targets):
                raise ValueError("Invalid number of parallel downloads")
            changes, baseline = plan.settings_patch(), None
            if not downloads.quick_install(plan, changes, parallel):
                return {"restart": False, "cancelled": True}
            # Another instance may have created settings during the download.
            if SETTINGS_FILE.exists():
                raise ValueError("Settings already exist")
        else:
            changes, baseline = params["settings"], params["baseline"]
        result = self.service.commit_changes(
            changes, baseline=baseline, origin="setup", force_write=True, force_glossary=method == "commit",
            reset_positions=method == "commit" and params.get("resetPositions"),
        )
        if result.glossary_error:
            return {"restart": False, "glossaryError": result.glossary_error}
        if not result:
            raise ValueError(result.error or t("settings_save_failed"))
        self.saved = True
        if method == "install":
            for target in plan.targets:
                if target.asset.runtime_executable:
                    with suppress(OSError):
                        partial_path(target.asset, target.directory).unlink(missing_ok=True)
        return {"restart": True}

    def close(self):
        return RESTART_EXIT_CODE if self.saved else 0


def main():
    from livetranslate.desktop.host import Desktop
    initialize_layout()
    if SETTINGS_FILE.exists():
        return RESTART_EXIT_CODE
    return Desktop().run(Setup(), setup=True)

"""First-run protocol. No ASR/translation worker is launched before commit."""
from copy import deepcopy

from livetranslate.asr.local_settings import CRISPASR_EXECUTABLE
from livetranslate.config.defaults import STARTUP_CONFIG
from livetranslate.config.first_run import build_plan, detect_hardware
from livetranslate.config.service import SettingsService
from livetranslate.desktop import editor
from livetranslate.i18n import t
from livetranslate.launch_entry import RESTART_EXIT_CODE
from livetranslate.paths import CRISPASR_DIR, SETTINGS_FILE, initialize_layout


class Setup:
    def __init__(self):
        self.service = SettingsService(deepcopy(STARTUP_CONFIG), {})
        self.service.initialize_effective()
        self.hardware = None
        self.saved = False

    def settings(self):
        return self.service.snapshot()

    def handle(self, method, params, downloads):
        if method == "detect":
            self.hardware = hw = detect_hardware()
            return {"cuda": ".".join(map(str, hw.cuda)) if hw.cuda else None, "memory": hw.vram_mib,
                    "name": hw.name, "choice": hw.needs_cuda_choice,
                    "unsupported": hw.cuda is not None and hw.cuda < (12, 4)}
        if method not in {"install", "commit"}:
            raise ValueError("Complete initial setup first")
        if self.saved or SETTINGS_FILE.exists():
            raise ValueError("Settings already exist")
        if method == "install":
            if self.hardware is None:
                raise ValueError("Detect hardware first")
            plan = build_plan(self.hardware, params.get("cuda"))
            ready, message = editor._probe("crispasr", CRISPASR_DIR)
            if not ready:
                raise ValueError(
                    f"Quick setup requires a current CrispASR build with silero+euphon support "
                    f"in {CRISPASR_DIR}. {message}"
                )
            # The stable archives predate the ensemble. Keep the compatible
            # runtime already installed and fetch only the five remaining files.
            targets = [(target.asset, target.directory) for target in plan.targets
                       if target.asset.runtime_executable != CRISPASR_EXECUTABLE]
            if not downloads.install(targets):
                return {"restart": False, "cancelled": True}
            changes, baseline = plan.settings_patch(), None
        else:
            changes, baseline = params["settings"], params["baseline"]
        if SETTINGS_FILE.exists():
            raise ValueError("Settings already exist")
        result = self.service.commit_changes(changes, baseline=baseline, origin="setup", force_write=True,
                                             force_glossary=method == "commit")
        if not result:
            raise ValueError(t("settings_save_failed"))
        self.saved = True
        return {"restart": True, "warning": result.glossary_error, "settings": self.settings()}

    def close(self):
        return RESTART_EXIT_CODE if self.saved else 0


def main():
    from livetranslate.desktop.host import Desktop
    initialize_layout()
    if SETTINGS_FILE.exists():
        return RESTART_EXIT_CODE
    return Desktop().run(Setup(), setup=True)

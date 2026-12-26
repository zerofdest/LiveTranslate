"""Bind the overlay and tray quick selectors to one committed settings view."""
from dataclasses import dataclass
import hashlib

from PyQt6.QtCore import QObject, QSignalBlocker, QThreadPool, pyqtSignal
from PyQt6.QtGui import QAction, QActionGroup
from PyQt6.QtWidgets import QMenu

from livetranslate.asr.local_settings import ASR_DEFAULT, ASR_MODELS, CRISPASR_SETTINGS
from livetranslate.config.defaults import (
    ASR_LANGUAGE_MODELS_KEY, DEFAULT_SOURCE_LANGUAGE, DEFAULT_TARGET_LANGUAGE, HAAS_ASR_MODEL, USER_DEFAULTS,
)
from livetranslate.i18n import (
    SOURCE_LANGUAGES, source_language_selection, t,
    target_language_selection, target_languages_for_model,
)
from livetranslate.paths import MODEL_DIR, resolve_user_path
from livetranslate.translation.local.catalog import MODEL_ASSETS
from livetranslate.translation.local.config import LOCAL_BACKEND, selected_model
from livetranslate.translation.prompts import OPENAI_PROFILE
from livetranslate.ui.message_box import SilentMessageBox
from livetranslate.ui.settings.local_controls import show_asset_download

_HAAS_REMINDER_DISMISSED = "haas_download_reminder_dismissed"


@dataclass(frozen=True)
class Choice:
    value: object
    label: str
    enabled: bool = True


class _Selector(QObject):
    """Two Qt views of the same choices; only committed selection is displayed."""

    def __init__(self, parent, title, combo, request):
        super().__init__(parent)
        self.combo = combo
        self.menu = QMenu(title, parent)
        parent.addMenu(self.menu)
        self.group = QActionGroup(self.menu)
        self.group.setExclusive(True)
        self.request = request
        self.choices = ()
        self.selected = None
        self.combo.currentIndexChanged.connect(self._combo_changed)
        self.group.triggered.connect(self._menu_triggered)

    def update(self, choices, selected):
        choices = tuple(choices)
        if choices != self.choices:
            self.choices = choices
            with QSignalBlocker(self.combo):
                self.combo.clear()
                for action in self.group.actions():
                    self.group.removeAction(action)
                self.menu.clear()
                for choice in choices:
                    self.combo.addItem(choice.label, choice.value)
                    self.combo.model().item(self.combo.count() - 1).setEnabled(choice.enabled)
                    action = QAction(choice.label, self.menu, checkable=True)
                    action.setData(choice.value)
                    action.setEnabled(choice.enabled)
                    self.group.addAction(action)
                    self.menu.addAction(action)
                self.combo.setEnabled(sum(choice.enabled for choice in choices) > 1)
        self.selected = selected
        self.restore()

    def restore(self):
        with QSignalBlocker(self.combo):
            # Qt findData does not reliably compare Python tuples.
            index = next((i for i, choice in enumerate(self.choices)
                          if choice.value == self.selected), -1)
            self.combo.setCurrentIndex(index)
            self.combo.setToolTip(self.combo.currentText())
        for action in self.group.actions():
            action.setChecked(action.data() == self.selected)

    def _combo_changed(self, index):
        if index >= 0:
            self._request(self.combo.itemData(index))

    def _menu_triggered(self, action):
        self._request(action.data())

    def _request(self, value):
        # Qt selects optimistically. Restore before confirmation/dialogs so
        # cancel, a busy validation or a failed save cannot display a draft.
        self.restore()
        if value != self.selected and any(
                c.value == value and c.enabled for c in self.choices):
            self.request(value)


class QuickSelectionControls(QObject):
    """One catalog, selection state and dispatch path for both quick-access UIs."""

    _haas_checked = pyqtSignal(int, object, bool)

    def __init__(self, service, panel, overlay, menu, commit):
        super().__init__(menu)
        self.service = service
        self.panel = panel
        self._commit = commit
        self._asr_generation = 0
        self._haas_checked.connect(self._on_haas_checked)
        combos = overlay.selection_combos
        def switch_model(choice):
            panel.switch_model_from_quick_controls(*choice)

        self.asr_model = _Selector(menu, t("tray_menu_asr_model"), combos["asr_model"], switch_model)
        self.translation_model = _Selector(
            menu, t("tray_menu_translation_model"), combos["translation_model"], switch_model)
        self.target_language = _Selector(
            menu, t("tray_menu_target_lang"), combos["target_language"],
            lambda code: commit({"target_language": code}))
        self.source_language = _Selector(
            menu, t("tray_menu_asr_lang"), combos["asr_language"],
            self._select_source_language)
        service.committed.connect(self._on_commit)
        self.sync()

    def _on_commit(self, previous, current, origin):
        if any(previous.get(key) != current.get(key) for key in (
                CRISPASR_SETTINGS, "asr_language", ASR_LANGUAGE_MODELS_KEY)):
            self._asr_generation += 1
        if origin == "startup" or any(previous.get(key) != current.get(key) for key in (
                "models", "active_model", "translation_backend", LOCAL_BACKEND,
                CRISPASR_SETTINGS, "target_language", "asr_language")):
            self.sync()

    def _select_source_language(self, code):
        local = self.service.get(CRISPASR_SETTINGS) or {}
        current_model = local.get("asr_model") or ASR_DEFAULT
        preferences = self.service.get(ASR_LANGUAGE_MODELS_KEY)
        model = preferences["ja" if code == "ja" else "other"]
        changes = {"asr_language": code}
        if model == current_model:
            self._commit(changes)
            return
        # Japanese can take effect with Cohere while the optional Haas model is checked.
        if model == HAAS_ASR_MODEL and not self._commit(changes):
            return

        try:
            directory = resolve_user_path(local.get("model_path") or MODEL_DIR)
            asset = ASR_MODELS[model]
            needs_download = model != HAAS_ASR_MODEL and not (directory / asset.filename).is_file()
        except (OSError, RuntimeError, ValueError) as error:
            SilentMessageBox.warning(self.panel, t("local_download"), str(error))
            return
        generation = self._asr_generation
        if model == HAAS_ASR_MODEL:
            QThreadPool.globalInstance().start(lambda: self._verify_haas_model(generation, directory))
            return

        if not self.panel.confirm_model_switch() or generation != self._asr_generation:
            return
        if needs_download and not show_asset_download(self.panel, asset, directory):
            return
        if generation == self._asr_generation:
            changes[CRISPASR_SETTINGS] = {"asr_model": model}
            self._commit(changes)

    def _verify_haas_model(self, generation, directory):
        asset = ASR_MODELS[HAAS_ASR_MODEL]
        model_path = directory / asset.filename
        verified = False
        try:
            if model_path.is_file():
                digest = hashlib.sha256()
                with model_path.open("rb") as stream:
                    while chunk := stream.read(1024 * 1024):
                        if generation != self._asr_generation:
                            return
                        digest.update(chunk)
                verified = digest.hexdigest() == asset.sha256
        except OSError:
            pass
        try:
            self._haas_checked.emit(generation, directory, verified)
        except RuntimeError:
            pass  # The tray may have been destroyed while the file was being read.

    def _on_haas_checked(self, generation, directory, verified):
        if generation != self._asr_generation:
            return
        if not verified:
            if self.service.get(_HAAS_REMINDER_DISMISSED) is True:
                return
            buttons = SilentMessageBox.StandardButton
            answer = SilentMessageBox.question(
                self.panel, "Japanese Speech Recognition",
                "Haas-ja v1.5 is a Japanese-only model available for improved speech recognition.",
                buttons.Yes | buttons.Ignore,
                button_labels={buttons.Yes: "Download now", buttons.Ignore: "Don't remind me again"},
            )
            if generation != self._asr_generation:
                return
            if answer == buttons.Ignore:
                self._commit({_HAAS_REMINDER_DISMISSED: True})
                return
            if answer != buttons.Yes:
                return
            # The shared installer verifies the SHA-256 before publishing the model.
            if not show_asset_download(self.panel, ASR_MODELS[HAAS_ASR_MODEL], directory, auto_start=True):
                return

        if generation != self._asr_generation or not self.panel.confirm_model_switch():
            return
        if generation != self._asr_generation:
            return
        self._commit({CRISPASR_SETTINGS: {"asr_model": HAAS_ASR_MODEL}})

    def sync(self):
        service = self.service
        asr = (service.get(CRISPASR_SETTINGS) or {}).get("asr_model") or ASR_DEFAULT
        backend = service.get("translation_backend", USER_DEFAULTS["translation_backend"])
        translation = (selected_model(service.get(LOCAL_BACKEND) or {})
                       if backend == LOCAL_BACKEND else service.get("active_model"))
        model = service.active_model()

        self.asr_model.update(
            (Choice(("asr", name), name) for name in ASR_MODELS), ("asr", asr))
        translations = [Choice((LOCAL_BACKEND, name), name) for name in MODEL_ASSETS]
        translations.extend(
            Choice((OPENAI_PROFILE, i), "API: " + entry.get("name", entry.get("model", "?")))
            for i, entry in enumerate(service.get("models", [])))
        self.translation_model.update(translations, (backend, translation))

        self.source_language.update(
            (Choice(code, f"{code} - {t('asr_lang_auto') if code == 'auto' else name}")
             for code, name in SOURCE_LANGUAGES),
            source_language_selection(service.get("asr_language", DEFAULT_SOURCE_LANGUAGE), asr))
        self.target_language.update(
            (Choice(code, f"{code} - {name}") for code, name in target_languages_for_model(model)),
            target_language_selection(service.get("target_language", DEFAULT_TARGET_LANGUAGE), model))

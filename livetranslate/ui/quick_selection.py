"""Bind the overlay and tray quick selectors to one committed settings view."""
from dataclasses import dataclass

from PyQt6.QtCore import QObject, QSignalBlocker
from PyQt6.QtGui import QAction, QActionGroup
from PyQt6.QtWidgets import QMenu

from livetranslate.asr.local_settings import ASR_DEFAULT, ASR_MODELS, CRISPASR_SETTINGS
from livetranslate.config.defaults import DEFAULT_SOURCE_LANGUAGE, DEFAULT_TARGET_LANGUAGE, USER_DEFAULTS
from livetranslate.i18n import (
    SOURCE_LANGUAGES, source_language_selection, source_languages_for_model, t,
    target_language_selection, target_languages_for_model,
)
from livetranslate.translation.local.catalog import MODEL_ASSETS
from livetranslate.translation.local.config import LOCAL_BACKEND, selected_model
from livetranslate.translation.prompts import OPENAI_PROFILE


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

    def __init__(self, service, panel, overlay, menu, commit):
        super().__init__(menu)
        self.service = service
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
            lambda code: commit({"asr_language": code}))
        service.committed.connect(self._on_commit)
        self.sync()

    def _on_commit(self, previous, current, origin):
        if origin == "startup" or any(previous.get(key) != current.get(key) for key in (
                "models", "active_model", "translation_backend", LOCAL_BACKEND,
                CRISPASR_SETTINGS, "target_language", "asr_language")):
            self.sync()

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

        allowed = dict(source_languages_for_model(asr))
        self.source_language.update(
            (Choice(code, f"{code} - {t('asr_lang_auto') if code == 'auto' else name}",
                    code in allowed) for code, name in SOURCE_LANGUAGES),
            source_language_selection(service.get("asr_language", DEFAULT_SOURCE_LANGUAGE), asr))
        self.target_language.update(
            (Choice(code, f"{code} - {name}") for code, name in target_languages_for_model(model)),
            target_language_selection(service.get("target_language", DEFAULT_TARGET_LANGUAGE), model))

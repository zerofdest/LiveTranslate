"""Portable application paths and one-time legacy layout compatibility."""

import json
import shutil
from pathlib import Path

PACKAGE_DIR = Path(__file__).resolve().parent
APP_DIR = PACKAGE_DIR.parent
RESOURCE_DIR = PACKAGE_DIR / "resources"
DATA_DIR = APP_DIR / "data"
RUNTIME_DIR = APP_DIR / "runtime"
TOOLS_DIR = APP_DIR / "tools"
MODEL_DIR = APP_DIR / "models"

DEFAULT_CONFIG_FILE = RESOURCE_DIR / "config.yaml"
SETTINGS_FILE = DATA_DIR / "user_settings.json"
LOCALE_DIR = RESOURCE_DIR / "locales"
CHANGELOG_DIR = RESOURCE_DIR / "changelog"
LOG_DIR = DATA_DIR / "logs"
TRANSCRIPT_DIR = DATA_DIR / "transcripts"
ASSET_DIR = DATA_DIR / "assets"
GLOSSARY_DIR = DATA_DIR / "glossary"
PLAMO_RUNTIME_DIR = RUNTIME_DIR / "plamo"
PLAMO_HISTORY_FILE = PLAMO_RUNTIME_DIR / "source_history.txt"
PLAMO_GLOSSARY_FILE = PLAMO_RUNTIME_DIR / "glossary.json"
LLAMA_DIR = TOOLS_DIR / "llama.cpp"
LEGACY_LLAMA_DIR = APP_DIR / "llama.cpp"

# Keep an existing legacy installation working without moving large binaries.
DEFAULT_LLAMA_DIR = (
    LEGACY_LLAMA_DIR
    if (LEGACY_LLAMA_DIR / "llama-server.exe").is_file()
    and not (LLAMA_DIR / "llama-server.exe").is_file()
    else LLAMA_DIR
)


def resolve_user_path(value: str | Path) -> Path:
    """Resolve relative user paths from the application root, never CWD."""
    path = Path(value).expanduser()
    return path if path.is_absolute() else (APP_DIR / path).resolve()


def config_file() -> Path:
    """Preserve a legacy root config.yaml when upgrading in place."""
    legacy = APP_DIR / "config.yaml"
    return legacy if legacy.is_file() else DEFAULT_CONFIG_FILE


def initialize_layout() -> None:
    """Prepare writable paths and migrate old data without overwriting it."""
    for directory in (DATA_DIR, PLAMO_RUNTIME_DIR, TOOLS_DIR, MODEL_DIR,
                      GLOSSARY_DIR, ASSET_DIR):
        directory.mkdir(parents=True, exist_ok=True)

    # Old generated history is session state, not a durable transcript.
    # Preserve committed glossary content while migrating its settings revision.
    legacy_settings = APP_DIR / "user_settings.json"
    legacy_glossary = APP_DIR / "glossary.json"
    if not SETTINGS_FILE.exists() and legacy_settings.is_file():
        from livetranslate.storage.atomic import atomic_text

        raw = legacy_settings.read_text(encoding="utf-8-sig")
        try:
            settings = json.loads(raw)
            local = settings.get("llama_cpp_local") or {}
        except (ValueError, AttributeError):
            local = {}
        if (isinstance(local, dict) and local.get("glossary_enabled")
                and local.get("glossary_revision") and legacy_glossary.is_file()
                and not PLAMO_GLOSSARY_FILE.exists()):
            atomic_text(PLAMO_GLOSSARY_FILE, legacy_glossary.read_text(encoding="utf-8-sig"))
        atomic_text(SETTINGS_FILE, raw)

    # Rename only when there is no destination. Never merge or overwrite files.
    for name, destination in (("logs", LOG_DIR), ("transcripts", TRANSCRIPT_DIR)):
        source = APP_DIR / name
        if source.is_dir() and not destination.exists():
            shutil.move(str(source), str(destination))
        destination.mkdir(parents=True, exist_ok=True)

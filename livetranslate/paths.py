"""Canonical portable application paths."""

from livetranslate.config.defaults import ASR_PATH_DEFAULTS, LOCAL_TRANSLATION_DEFAULTS

from pathlib import Path

PACKAGE_DIR = Path(__file__).resolve().parent
APP_DIR = PACKAGE_DIR.parent
RESOURCE_DIR = PACKAGE_DIR / "resources"
DATA_DIR = APP_DIR / "data"
PYCACHE_DIR = APP_DIR / "__pycache__"
MODEL_DIR = APP_DIR / LOCAL_TRANSLATION_DEFAULTS["model_path"]

LLAMA_DIR = APP_DIR / LOCAL_TRANSLATION_DEFAULTS["llama_path"]
CRISPASR_DIR = APP_DIR / ASR_PATH_DEFAULTS["crispasr_path"]
DEFAULT_LLAMA_DIR = LLAMA_DIR
DEFAULT_CONFIG_FILE = PACKAGE_DIR / "config" / "defaults.py"
LOCALE_DIR = RESOURCE_DIR / "locales"
CHANGELOG_DIR = RESOURCE_DIR / "changelog"
LOG_DIR = DATA_DIR / "logs"
TRANSCRIPT_DIR = DATA_DIR / "transcripts"
ASSET_DIR = DATA_DIR / "assets"
GLOSSARY_DIR = DATA_DIR / "glossary"
PLAMO_HISTORY_FILE = DATA_DIR / "plamo_source_history.txt"
PLAMO_GLOSSARY_FILE = DATA_DIR / "glossary.json"
HYMT_GLOSSARY_FILE = DATA_DIR / "Hy-MT3_glossary.txt"
SETTINGS_FILE = DATA_DIR / "user_settings.json"

def resolve_user_path(value: str | Path) -> Path:
    """Resolve relative user paths from the application root, never CWD."""
    path = Path(value).expanduser()
    return path if path.is_absolute() else (APP_DIR / path).resolve()


def initialize_layout() -> None:
    """Create the current writable application directories."""
    for directory in (DATA_DIR, MODEL_DIR,
                      GLOSSARY_DIR, ASSET_DIR, LOG_DIR, TRANSCRIPT_DIR):
        directory.mkdir(parents=True, exist_ok=True)

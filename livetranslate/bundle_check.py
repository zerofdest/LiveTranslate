"""Offline release check. Do not open audio devices or write user settings."""
import sys


def check_bundle():
    if not getattr(sys, "frozen", False):
        raise SystemExit("Run LiveTranslate.exe --check-bundle in the built directory.")

    from pathlib import Path
    import ssl

    import certifi
    import httpx
    import numpy as np
    import psutil
    import pyaudiowpatch

    from livetranslate import i18n
    from livetranslate.desktop.host import UI_EXE
    from livetranslate.paths import APP_DIR, CHANGELOG_DIR, DATA_DIR, RESOURCE_DIR

    if APP_DIR != Path(sys.executable).resolve().parent or DATA_DIR != APP_DIR / "data":
        raise RuntimeError("Invalid application root")
    if not RESOURCE_DIR.is_relative_to(APP_DIR / "_internal"):
        raise RuntimeError("Resources outside the bundled runtime")
    for file in (UI_EXE, UI_EXE.with_name("WebView2Loader.dll"), APP_DIR / "THIRD-PARTY-NOTICES.txt",
                 RESOURCE_DIR / "obs" / "overlay.html", RESOURCE_DIR / "obs" / "overlay.js",
                 RESOURCE_DIR / "obs" / "caption.mjs",
                 *(CHANGELOG_DIR / f"{lang}.md" for lang, _ in i18n.UI_LANGUAGES)):
        if not file.is_file() or not file.stat().st_size:
            raise FileNotFoundError(str(file))
    for lang, _ in i18n.UI_LANGUAGES:
        i18n.set_lang(lang)
        if i18n.get_lang() != lang or i18n.t("copy_original") == "copy_original":
            raise RuntimeError(f"Missing or empty locale: {lang}")

    # Exercise the extension modules and HTTPX's optional SOCKS transport.
    np.zeros(2, dtype=np.float32).mean()
    psutil.Process().memory_info()
    pyaudiowpatch.get_portaudio_version()
    context = ssl.create_default_context(cafile=certifi.where())
    with httpx.Client(verify=context, proxy="socks5://127.0.0.1:1080", trust_env=False):
        pass
    print("LiveTranslate onedir check passed.")
    return 0

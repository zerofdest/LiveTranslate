# -*- mode: python ; coding: utf-8 -*-
"""Build one console executable with a private Python runtime and a sibling UI."""
from pathlib import Path
from shutil import copy2
import sys

root = Path(SPECPATH)
package = root / "livetranslate"
windows = sys.platform == "win32"

# PyInstaller's hooks handle numpy.libs, psutil and the certifi CA bundle.
# PyAudioWPatch's native module is top-level in its Windows wheels.
analysis = Analysis(
    [str(package / "__main__.py")],
    pathex=[str(root)],
    datas=[
        (str(file), str(file.parent.relative_to(root)))
        for pattern in ("resources/locales/*.yaml", "resources/changelog/*.md", "resources/obs/*")
        for file in sorted(package.glob(pattern)) if file.is_file()
    ],
    hiddenimports=["socksio", "certifi"] + (["_portaudiowpatch"] if windows else []),
    runtime_hooks=[str(root / "scripts/pyi_windows.py")] if windows else [],
    excludes=["pytest", "tkinter"],
)
pyz = PYZ(analysis.pure)
exe = EXE(
    pyz, analysis.scripts, [],
    exclude_binaries=True,
    name="LiveTranslate",
    console=True,  # Native ASR log capture and Windows Terminal tabs need stdio.
    contents_directory="_internal",
    icon=str(root / "desktop/src-tauri/icons/icon.ico") if windows else None,
    upx=False,
)
bundle = COLLECT(
    exe, analysis.binaries, analysis.datas,
    name="LiveTranslate",
    upx=False,
)

# The Tauri executable loads WebView2Loader next to itself. Keep these files
# outside _internal. Never copy a user's data, engines, models or all of tools/.
target = Path(bundle.name)
(target / "tools").mkdir(exist_ok=True)
for filename in ("livetranslate-ui.exe", "WebView2Loader.dll"):
    copy2(root / "tools" / filename, target / "tools" / filename)
copy2(root / "THIRD-PARTY-NOTICES.txt", target / "THIRD-PARTY-NOTICES.txt")
for filename in ("README.md", "LICENSE"):
    if (root / filename).is_file():
        copy2(root / filename, target / filename)

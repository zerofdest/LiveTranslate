"""Desktop editor operations. Paths are relative to the portable application."""
import base64
from functools import lru_cache
import os
from pathlib import Path
import re
import subprocess
import threading
import webbrowser

from livetranslate.asr.local_settings import (
    CRISPASR_EXECUTABLE, VAD_DEFAULT, parse_crispasr_version, version_status,
)
from livetranslate.config.defaults import SUBTITLE_LINE_DEFAULTS
from livetranslate.desktop.metadata import ASSETS, BENCHMARK, FLUSHER, FOLDERS, RELEASES
from livetranslate.i18n import t
from livetranslate.paths import GLOSSARY_DIR, resolve_user_path
from livetranslate.subtitles.defaults import effective_subtitle_settings
from livetranslate.assets import LLAMA_EXECUTABLE, MIN_LLAMA_BUILD
from livetranslate.translation.local.config import LLAMA_SERVER_EXECUTABLE, LOCAL_BACKEND
from livetranslate.translation.local.downloads import DownloadCancelled, download_asset, verify_model


def _validation_result(ready, key, **values):
    # Keep the formatted message for existing callers; the renderer can style
    # the fixed localized copy separately from filenames and version numbers.
    return {"ready": ready, "message": t(key).format(**values),
            "messageKey": key, "messageValues": values}


def _probe(group, directory):
    is_asr = group == "crispasr"
    name = CRISPASR_EXECUTABLE if is_asr else LLAMA_EXECUTABLE
    exe = directory / name
    if not exe.is_file():
        return _validation_result(False, "crispasr_missing" if is_asr else "local_llama_missing")
    if not is_asr and not (directory / LLAMA_SERVER_EXECUTABLE).is_file():
        return _validation_result(False, "local_llama_server_missing")
    if is_asr:
        from livetranslate.asr.native import missing_runtime_files
        missing = missing_runtime_files(directory)
        if missing:
            return _validation_result(False, "local_model_missing", filename=", ".join(missing))
    try:
        output = subprocess.run(
            [str(exe), "--version"], cwd=directory, check=True, timeout=5,
            stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
            text=True, encoding="utf-8", errors="replace",
            creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0),
        ).stdout
    except (subprocess.SubprocessError, OSError):
        output = ""
    if is_asr:
        version = parse_crispasr_version(output)
        key = version_status(version)
        return _validation_result(key == "crispasr_version_ok", key, version=".".join(map(str, version or ())))
    match = re.search(r"\bbuild\s+b?(\d+)\b", output, re.I) or re.search(r"(?m)^\s*version:\s*(\d+)\s*\(", output)
    if not match:
        return _validation_result(False, "local_version_failed")
    build = int(match.group(1))
    key = "local_version_ok" if build >= MIN_LLAMA_BUILD else "local_version_old"
    return _validation_result(True, key, build=build, minimum=MIN_LLAMA_BUILD)


def validate(settings, group="all"):
    asr, local = settings["crispasr_local"], settings[LOCAL_BACKEND]
    targets = {
        "crispasr": (asr.get("crispasr_path"), None),
        "asr": (asr.get("model_path"), asr["asr_model"]),
        "vad": (asr.get("model_path"), VAD_DEFAULT),
        "llama": (local.get("llama_path"), None),
        "translation": (local.get("model_path"), local["model"]),
    }
    if group == "all" and settings["translation_backend"] != LOCAL_BACKEND:
        del targets["llama"], targets["translation"]
    results = {}
    for key in targets if group == "all" else [group]:
        folder, model = targets[key]
        directory = resolve_user_path(folder or FOLDERS[key])
        if model is None:
            results[key] = _probe(key, directory)
        else:
            asset = ASSETS[key][model]
            assets = asset if isinstance(asset, tuple) else (asset,)
            missing = [item.filename for item in assets if not (directory / item.filename).is_file()]
            invalid = [] if missing else [
                item.filename for item in assets if not verify_model(item, directory / item.filename)
            ]
            ready = not (missing or invalid)
            names = missing or invalid or [item.filename for item in assets]
            status = "local_model_missing" if missing else "local_model_invalid" if invalid else "local_model_found"
            results[key] = _validation_result(ready, status, filename=" + ".join(names))
    return results


def open_path(path="", kind=None):
    if path in {*RELEASES.values(), BENCHMARK, FLUSHER}:
        return webbrowser.open(path)
    location = resolve_user_path(path or GLOSSARY_DIR)
    if kind == "parent" and path:
        location = location.parent
    if kind in ("glossary", "editGlossary") and path:
        if not location.is_file():
            raise FileNotFoundError(str(location))
        if kind == "editGlossary" or location.suffix.lower() not in {".txt", ".tsv", ".csv", ".json", ".md", ".yaml", ".yml"}:
            # Text editors can open custom glossary extensions without invoking
            # a shell association for an executable/script.
            subprocess.Popen([str(Path(os.environ["SystemRoot"]) / "System32/notepad.exe"), str(location)])
            return True
    elif not location.is_dir():
        raise NotADirectoryError(str(location))
    os.startfile(str(location))
    return True


@lru_cache(maxsize=1)
def fonts():
    families = {"Segoe UI", "Microsoft YaHei", "Microsoft JhengHei", "Yu Gothic UI", "Consolas", "Arial"}
    if os.name == "nt":
        import winreg
        for root in (winreg.HKEY_LOCAL_MACHINE, winreg.HKEY_CURRENT_USER):
            try:
                with winreg.OpenKey(root, r"SOFTWARE\Microsoft\Windows NT\CurrentVersion\Fonts") as key:
                    for i in range(winreg.QueryInfoKey(key)[1]):
                        name = winreg.EnumValue(key, i)[0].split(" (")[0]
                        families.update(name.split(" & "))
            except OSError:
                continue
    return sorted(families, key=str.casefold)


def subtitle_state(settings):
    cfg = dict(effective_subtitle_settings(settings))
    cfg["lines"] = [{**SUBTITLE_LINE_DEFAULTS, **line} for line in cfg.get("lines", [])]
    return cfg


def background(settings, path):
    """Resolve only configured background images. No arbitrary filesystem API."""
    cfg = subtitle_state(settings)
    if not path or not any(line.get("bg_image") == path for line in [cfg, *cfg["lines"]]):
        raise ValueError("Unknown background")
    mime, data = background_image(path)
    return f"data:{mime};base64," + base64.b64encode(data).decode("ascii")


def background_image(path):
    """Read a background that the caller has matched to its configuration."""
    file = resolve_user_path(path)
    mime = {".jpg": "jpeg", ".jpeg": "jpeg", ".webp": "webp", ".png": "png", ".bmp": "bmp"}.get(file.suffix.lower())
    if not mime or not file.is_file() or file.stat().st_size > 10 * 1024 * 1024:
        raise ValueError("Expected PNG, JPEG, BMP or WebP up to 10 MiB")
    return f"image/{mime}", file.read_bytes()


class Downloads:
    def __init__(self, emit):
        self.emit = emit
        self._cancel = threading.Event()
        self._lock = threading.Lock()

    def cancel(self):
        self._cancel.set()

    def install(self, targets, *, quick=False):
        if not self._lock.acquire(blocking=False):
            raise ValueError(t("local_downloading"))
        try:
            self._cancel.clear()
            for i, (asset, folder) in enumerate(targets, start=1):
                title = f"{i}/{len(targets)} · {asset.filename}"
                last = None

                def progress(percent, installing=False):
                    nonlocal last
                    if (percent, installing) != last:
                        last = (percent, installing)
                        self.emit("progress", dict(title=title, percent=percent, installing=installing))

                progress(-1)
                options = {"keep_archive": True} if quick and asset.runtime_executable else {}
                download_asset(asset, folder, self._cancel, progress, lambda: progress(-1, True), **options)
            return not self._cancel.is_set()
        except DownloadCancelled:
            return False
        finally:
            self._lock.release()

    def asset(self, group, key, directory=""):
        item = ASSETS[group][VAD_DEFAULT if group == "vad" else key]
        assets = item if isinstance(item, tuple) else (item,)
        folder = resolve_user_path(directory or FOLDERS[group])
        return self.install([(asset, folder) for asset in assets])

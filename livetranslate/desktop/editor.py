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
from livetranslate.launch_entry import _python_module_command
from livetranslate.paths import APP_DIR, GLOSSARY_DIR, resolve_user_path
from livetranslate.subtitles.defaults import effective_subtitle_settings
from livetranslate.assets import LLAMA_EXECUTABLE, MIN_LLAMA_BUILD, RECOMMENDED_LLAMA_BUILD, version_level
from livetranslate.cuda import resolve_cuda, dll_version, runtime_env
from livetranslate.translation.local.config import LLAMA_SERVER_EXECUTABLE, LOCAL_BACKEND
from livetranslate.translation.local.downloads import (DownloadCancelled, download_asset, library_receipt, verify_model,
    prepare_download, stage_local_files, install_prepared)


def _validation_result(ready, key, **values):
    # Keep the formatted message for existing callers; the renderer can style
    # the fixed localized copy separately from filenames and version numbers.
    return {"ready": ready, "message": t(key).format(**values),
            "messageKey": key, "messageValues": values}


def _probe(group, directory, *, details=True):
    major, paths = resolve_cuda(directory)
    result = _engine(group, directory, runtime_env(directory, paths))
    result["update"] = result["messageKey"].endswith("_update")
    if major is None:
        if (directory / "ggml.dll").is_file():
            vulkan = (directory / "ggml-vulkan.dll").is_file()
            suffix = ("vulkan.tar.gz" if vulkan else "x86_64.tar.gz") if group == "crispasr" else (
                "vulkan-x64.zip" if vulkan else "cpu-x64.zip")
            result["package"] = next((name for name in ASSETS[group] if name.endswith(suffix)), None)
        return result
    missing = [stem for stem in ("cublas", "cublasLt", "cudart") if stem not in paths]
    cuda = {"ready": not missing, "major": major,
            "versions": {k: dll_version(p) or "?" for k, p in paths.items()} if details else {}}
    if major == 12:
        if group == "crispasr":
            flavor = "cuda126" if result.pop("variant", None) == "cuda126" else "cuda"
            cuda["package"] = f"{flavor}-runtime.zip"
            suffix = f"-{flavor}.tar.gz"
        else:
            suffix = "-cuda-12.4-x64.zip"
            cuda["package"] = next(k for k in ASSETS["llama_cuda"] if k.endswith(suffix))
        result["package"] = next(k for k in ASSETS[group] if k.endswith(suffix))
    if missing:
        cuda.update(_validation_result(False, "cuda_missing", filename=", ".join(missing)))
        # A missing runtime can itself prevent --version from executing.
        if result["ready"] or result["messageKey"].endswith("_failed"):
            result["repair"] = group + "_cuda"
        result["ready"] = False
    result["cuda"] = cuda
    return result


def _crisp_version(version):
    key = version_status(version)
    return _validation_result(key.endswith(("_ok", "_update")), key,
                              version=".".join(map(str, version or ())))


def _engine(group, directory, env):
    is_asr = group == "crispasr"
    name = CRISPASR_EXECUTABLE if is_asr else LLAMA_EXECUTABLE
    exe = directory / name
    dll_only = is_asr and not exe.is_file() and (directory / "crispasr.dll").is_file()
    if not exe.is_file() and not dll_only:
        return _validation_result(False, "crispasr_missing" if is_asr else "local_llama_missing")
    if not is_asr and not (directory / LLAMA_SERVER_EXECUTABLE).is_file():
        return _validation_result(False, "local_llama_server_missing")
    if is_asr:
        from livetranslate.asr.native import missing_runtime_files
        missing = missing_runtime_files(directory)
        if missing:
            return _validation_result(False, "local_model_missing", filename=", ".join(missing))
        receipt = library_receipt(directory)
        if receipt:
            version, variant = receipt
            return {**_crisp_version(version), "variant": variant}
    command = (_python_module_command("livetranslate", "--crisp-version", str(directory))
               if dll_only else [str(exe), "--version"])
    try:
        output = subprocess.run(
            command, cwd=APP_DIR if dll_only else directory, env=env, check=True, timeout=5,
            stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
            text=True, encoding="utf-8", errors="replace",
            creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0),
        ).stdout
    except (subprocess.SubprocessError, OSError):
        output = ""
    if is_asr:
        return _crisp_version(parse_crispasr_version(output))
    match = re.search(r"\bbuild\s+b?(\d+)\b", output, re.I) or re.search(r"(?m)^\s*version:\s*(\d+)\s*\(", output)
    if not match:
        return _validation_result(False, "local_version_failed")
    build = int(match.group(1))
    level = version_level(build, MIN_LLAMA_BUILD, RECOMMENDED_LLAMA_BUILD)
    return _validation_result(level != "old", "local_version_" + level, build=build, minimum=MIN_LLAMA_BUILD)


def startup_repair(settings):
    for group, section, field in (("crispasr", "crispasr_local", "crispasr_path"),
                                  ("llama", LOCAL_BACKEND, "llama_path")):
        if group == "llama" and settings["translation_backend"] != LOCAL_BACKEND:
            continue
        folder = resolve_user_path(settings[section].get(field) or FOLDERS[group])
        result = _probe(group, folder, details=False)
        if not result["ready"]:
            return group
    return None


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


RUNTIME_GROUPS = frozenset(("crispasr", "llama", "crispasr_cuda", "llama_cuda"))


def runtime_catalog(group):
    if group not in RUNTIME_GROUPS:
        raise ValueError("Unknown runtime group")
    return {asset.filename: asset for item in ASSETS[group].values()
            for asset in (item if isinstance(item, tuple) else (item,))}


def runtime_plan(group, directory, filenames):
    """IPC may specify catalog names only, never URLs, digests or arbitrary executables."""
    catalog = runtime_catalog(group)
    if (not isinstance(filenames, list) or not filenames or
            not all(isinstance(name, str) and name in catalog for name in filenames) or
            len(set(filenames)) != len(filenames)):
        raise ValueError("Invalid runtime package selection")
    assets = tuple(catalog[name] for name in filenames)
    if len(assets) > 1 and (group != "crispasr_cuda" or
                            not all(a.filename.endswith("64_13.dll") for a in assets)):
        raise ValueError("Select one archive or CUDA 13 DLLs")
    if not isinstance(directory, str):
        raise ValueError("Invalid runtime directory")
    return assets, resolve_user_path(directory or FOLDERS[group]).resolve()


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

    def runtime(self, group, key, directory="", files=None, handoff=None):
        if not self._lock.acquire(blocking=False):
            raise ValueError(t("local_downloading"))
        try:
            self._cancel.clear()
            catalog = runtime_catalog(group)
            folder = resolve_user_path(directory or FOLDERS[group]).resolve()
            if files is not None:
                if not isinstance(files, list) or not all(isinstance(path, str) for path in files):
                    raise ValueError("Invalid local package selection")
                assets = stage_local_files(files, tuple(catalog.values()), folder, self._cancel,
                    lambda title, percent: self.emit("progress", {"title": title, "percent": percent,
                                                                 "installing": False, "verifying": True}))
            else:
                item = ASSETS[group][key]
                assets = item if isinstance(item, tuple) else (item,)
                for i, asset in enumerate(assets, 1):
                    title = f"{i}/{len(assets)} · {asset.filename}"
                    last = None
                    def progress(percent):
                        nonlocal last
                        if percent != last:
                            last = percent
                            self.emit("progress", {"title": title, "percent": percent,
                                                   "installing": False, "verifying": False})
                    progress(-1)
                    prepare_download(asset, folder, self._cancel, progress)
            names = [a.filename for a in assets]
            runtime_plan(group, str(folder), names)
            if self._cancel.is_set():
                return False
            if handoff is not None:
                # No file is replaced in the process which loaded the native engine.
                return handoff({"group": group, "directory": str(folder), "filenames": names})
            self._publish_runtime(assets, folder)
            return True
        except DownloadCancelled:
            return False
        finally:
            self._lock.release()

    def _publish_runtime(self, assets, folder):
        self.emit("progress", {"title": " + ".join(a.filename for a in assets),
                               "percent": -1, "verifying": True, "installing": False})
        install_prepared(assets, folder, self._cancel,
            lambda: self.emit("progress", {"title": " + ".join(a.filename for a in assets),
                                           "percent": -1, "verifying": False, "installing": True}))

    def resume_runtime(self, plan):
        if not self._lock.acquire(blocking=False):
            raise ValueError(t("local_downloading"))
        try:
            self._cancel.clear()
            assets, folder = runtime_plan(**plan)
            self._publish_runtime(assets, folder)
            return True
        except DownloadCancelled:
            return False
        finally:
            self._lock.release()

    def asset(self, group, key, directory=""):
        if group in RUNTIME_GROUPS:
            return self.runtime(group, key, directory)
        item = ASSETS[group][VAD_DEFAULT if group == "vad" else key]
        assets = item if isinstance(item, tuple) else (item,)
        folder = resolve_user_path(directory or FOLDERS[group])
        return self.install([(asset, folder) for asset in assets])

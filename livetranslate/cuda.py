"""Resolve CUDA dependencies without loading any engine or CUDA library."""
import ctypes as C
import mmap
from functools import lru_cache
from itertools import chain
import os
from pathlib import Path
import re

_CUDA_DLL_PREFIXES = ("cudart64_", "cublaslt64_", "cublas64_")


def _cuda_dll_names(directory):
    """The three CUDA runtime DLL families shipped by CrispASR (any version)."""
    try:
        return {path.name.lower() for path in directory.iterdir()
                if path.name.lower().startswith(_CUDA_DLL_PREFIXES)
                and path.suffix.lower() == ".dll" and path.is_file()}
    except OSError:
        return set()


def external_cuda_dirs(directory, environ):
    """Check CUDA_PATH, then PATH, without adding unrelated DLL directories."""
    cuda = environ.get("CUDA_PATH", "").strip().strip('"')
    candidates = []
    if cuda:
        root = Path(os.path.expandvars(cuda))
        candidates.extend((root / "bin" / "x64", root / "bin", root))
    candidates.extend(Path(os.path.expandvars(entry.strip().strip('"')))
                      for entry in environ.get("PATH", "").split(os.pathsep)
                      if entry.strip().strip('"'))
    seen = {os.path.normcase(str(directory))}
    for path in candidates:
        if not path.is_absolute():
            continue  # Do not turn empty or relative PATH entries into CWD searches.
        try:
            path = path.resolve(strict=True)
        except (OSError, RuntimeError):
            continue
        key = os.path.normcase(str(path))
        if key not in seen:
            seen.add(key)
            yield path


def description_version(description):
    match = re.search(r"\bVersion\s+(\d+(?:\.\d+)+)", description, re.I)
    return match.group(1) if match else None


def dll_version(path):
    """Read FileDescription, not FileVersion, via the Windows version resource."""
    if os.name != "nt":
        return None
    api = C.WinDLL("version", winmode=0x800)
    size = api.GetFileVersionInfoSizeW(str(path), None)
    if not size:
        return None
    data = C.create_string_buffer(size)
    if not api.GetFileVersionInfoW(str(path), 0, size, data):
        return None
    value, length = C.c_void_p(), C.c_uint()
    def query(key):
        return api.VerQueryValueW(data, key, C.byref(value), C.byref(length)) and value.value
    tables = ["040904b0", "040904e4"]
    if query(r"\VarFileInfo\Translation"):
        words = C.cast(value, C.POINTER(C.c_ushort))
        tables = [f"{words[i]:04x}{words[i+1]:04x}" for i in range(0, length.value // 4 * 2, 2)] + tables
    for table in tables:
        if query(fr"\StringFileInfo\{table}\FileDescription"):
            version = description_version(C.wstring_at(value, length.value))
            if version:
                return version
    return None


@lru_cache(maxsize=16)
def _backend_major(file, size, mtime_ns):
    # The file identity in the cache key changes on an in-place engine update.
    with file.open("rb") as stream, mmap.mmap(stream.fileno(), 0, access=mmap.ACCESS_READ) as image:
        for prefix in ("cudart64_", "cublas64_", "cublasLt64_"):
            for major in (13, 12):
                if image.find(f"{prefix}{major}.dll".encode()) >= 0:
                    return major
    return 0


def required_major(directory):
    """Use the backend's imported DLL names even if a different toolkit is installed."""
    found = False
    for file in directory.glob("ggml-cuda*.dll"):
        found = True
        try:
            info = file.stat()
            major = _backend_major(file, info.st_size, info.st_mtime_ns)
            if major:
                return major
        except (OSError, ValueError):
            continue
    return 0 if found else None


def resolve_cuda(directory):
    major = required_major(directory)
    if major is None:
        return None, {}
    paths = {}
    for folder in chain((directory,), external_cuda_dirs(directory, os.environ)):
        names = _cuda_dll_names(folder)
        if not major:
            major = next((m for m in (13, 12) if any(f"{p}{m}.dll" in names for p in _CUDA_DLL_PREFIXES)), 0)
        if not major:
            continue
        for stem in ("cublas", "cublasLt", "cudart"):
            name = f"{stem}64_{major}.dll"
            if name.lower() in names:
                paths.setdefault(stem, folder / name)
        if len(paths) == 3:
            break
    return major, paths


def runtime_env(directory, paths=None):
    if paths is None:
        _, paths = resolve_cuda(directory)
    extra = list(dict.fromkeys(str(p.parent) for p in paths.values() if p.parent != directory))
    if not extra:
        return None
    return {**os.environ, "PATH": os.pathsep.join([*extra, os.environ.get("PATH", "")])}

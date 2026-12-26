"""Windows PyInstaller runtime hook, executed once before the application."""
import ctypes
import os
import sys


def _configure_dll_search():
    # The bootloader's SetDllDirectory is inherited by external programs
    # (Tauri, wt.exe, llama-server, engine probes). Register the bundle for
    # CPython extension imports with a process-local cookie instead. Doing
    # this before threads start avoids changing search paths around Popen.
    cookie = os.add_dll_directory(sys._MEIPASS)
    reset = ctypes.WinDLL("kernel32.dll", use_last_error=True).SetDllDirectoryW
    reset.argtypes = (ctypes.c_wchar_p,)
    reset.restype = ctypes.c_int
    if not reset(None):
        raise ctypes.WinError(ctypes.get_last_error())
    return cookie


_livetranslate_dll_cookie = _configure_dll_search()

"""CrispASR startup selection and out-of-process installation."""
import json
import os
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parent
READY = ROOT / ".venv" / ".livetranslate-ready"
SETTINGS = ROOT / "user_settings.json"


def is_crispasr_install():
    try:
        return READY.read_text(encoding="ascii").strip() == "crispasr"
    except (OSError, UnicodeError):
        return False


def startup_engine():
    if is_crispasr_install():
        return "crispasr"
    try:
        saved = json.loads(SETTINGS.read_text(encoding="utf-8"))
        if isinstance(saved, dict) and saved.get("asr_engine"):
            return saved["asr_engine"]
    except (OSError, ValueError):
        pass
    import yaml
    with (ROOT / "config.yaml").open(encoding="utf-8") as stream:
        return (yaml.safe_load(stream).get("asr") or {}).get("asr_engine", "funasr")


def launch_crispasr_install():
    if os.name != "nt":
        raise OSError("The dependency installer is supported on Windows only.")
    # Use a separate console and wait for the entire GUI process to exit before
    # installing; Windows cannot replace DLLs loaded by the running application.
    return subprocess.Popen(
        [sys.executable, str(Path(__file__).resolve()), str(os.getpid())],
        cwd=ROOT, creationflags=subprocess.CREATE_NEW_CONSOLE,
    )


def wait_for_parent(pid):
    import ctypes
    from ctypes import wintypes
    kernel = ctypes.WinDLL("kernel32", use_last_error=True)
    kernel.OpenProcess.argtypes = [wintypes.DWORD, wintypes.BOOL, wintypes.DWORD]
    kernel.OpenProcess.restype = wintypes.HANDLE
    kernel.WaitForSingleObject.argtypes = [wintypes.HANDLE, wintypes.DWORD]
    kernel.WaitForSingleObject.restype = wintypes.DWORD
    kernel.CloseHandle.argtypes = [wintypes.HANDLE]
    handle = kernel.OpenProcess(0x00100000, False, pid)  # SYNCHRONIZE
    if not handle:
        if ctypes.get_last_error() == 87:  # Process already exited.
            return
        raise ctypes.WinError(ctypes.get_last_error())
    try:
        if kernel.WaitForSingleObject(handle, 0xFFFFFFFF) != 0:
            raise OSError("Could not wait for LiveTranslate to exit.")
    finally:
        kernel.CloseHandle(handle)


def install_crispasr_and_restart():
    # Read settings before installation; never change the engine on failure.
    settings = json.loads(SETTINGS.read_text(encoding="utf-8")) if SETTINGS.exists() else {}
    if not isinstance(settings, dict):
        raise ValueError("Invalid user settings")
    result = subprocess.run([
        "powershell.exe", "-NoProfile", "-ExecutionPolicy", "Bypass", "-File",
        str(ROOT / "install.ps1"), "-Mode", "crispasr", "-NoPause",
    ], cwd=ROOT)
    if result.returncode != 0 or not is_crispasr_install():
        raise RuntimeError("Installation failed. The previous engine setting was kept. Run install.bat to repair the environment.")
    settings["asr_engine"] = "crispasr"
    temporary = SETTINGS.with_suffix(".tmp")
    temporary.write_text(json.dumps(settings, indent=2, ensure_ascii=False), encoding="utf-8")
    temporary.replace(SETTINGS)
    # Keep the new console for normal application logs.
    return subprocess.call([sys.executable, str(ROOT / "main.py")], cwd=ROOT)


if __name__ == "__main__":
    try:
        wait_for_parent(int(sys.argv[1]))
        sys.exit(install_crispasr_and_restart())
    except Exception as exc:
        print(f"[ERROR] {exc}", file=sys.stderr)
        input("Press Enter to exit...")
        sys.exit(1)

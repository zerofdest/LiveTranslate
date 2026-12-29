"""Lightweight command dispatch, shared process constants and restart command."""
import time

RESTART_EXIT_CODE = 75
LAUNCHED_ENV = "LIVETRANSLATE_LAUNCHED"


def _python_module_command(module, *args):
    import sys

    if getattr(sys, "frozen", False):
        # sys.executable is the onedir launcher. It only accepts application
        # options, including the two dedicated GUI entry points below.
        roles = {
            "livetranslate": (),
            "livetranslate.app": ("--app",),
            "livetranslate.first_run": ("--first-run",),
        }
        return [sys.executable, *roles[module], *args]

    from livetranslate.paths import PYCACHE_DIR

    return [sys.executable, "-X", f"pycache_prefix={PYCACHE_DIR}", "-m", module, *args]


def restart_after_exit():
    """Restart a GUI process launched outside the managed launcher."""
    import os
    import subprocess

    from livetranslate.paths import APP_DIR

    subprocess.Popen(
        _python_module_command("livetranslate", "--wait-for", str(os.getpid())),
        cwd=APP_DIR,
    )


def main(entry_ns=None):
    entry_ns = time.perf_counter_ns() if entry_ns is None else entry_ns
    import argparse
    import sys

    parser = argparse.ArgumentParser(description="Start LiveTranslate and its Terminal tabs.")
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--check-bundle", action="store_true",
                      help="Check the frozen runtime and bundled resources offline, then exit.")
    mode.add_argument("--crisp-version", help=argparse.SUPPRESS)
    mode.add_argument("--app", action="store_true", help=argparse.SUPPRESS)
    mode.add_argument("--first-run", action="store_true", help=argparse.SUPPRESS)
    mode.add_argument("--window")
    mode.add_argument("--server-tab", nargs=2, metavar=("PORT", "TOKEN"))
    mode.add_argument("--asr-log-tab", nargs=2, metavar=("PORT", "TOKEN"))
    mode.add_argument("--wait-for", type=int, metavar="PID")
    parser.add_argument("--bootstrap-port", type=int)
    parser.add_argument("--bootstrap-token")
    args = parser.parse_args()
    if args.check_bundle:
        from livetranslate.bundle_check import check_bundle
        return check_bundle()
    try:
        # Explicit lazy imports let PyInstaller discover both entry points
        # without loading the application in the launcher or Terminal tabs.
        if args.crisp_version:
            # Isolate a manually installed DLL from the GUI and release its file lock on exit.
            import ctypes
            import os
            from contextlib import ExitStack
            from pathlib import Path
            from livetranslate.cuda import resolve_cuda
            folder = Path(args.crisp_version).resolve()
            with ExitStack() as stack:
                _, paths = resolve_cuda(folder)
                for directory in {folder, *(path.parent for path in paths.values())}:
                    stack.enter_context(os.add_dll_directory(str(directory)))
                dll = ctypes.CDLL(str(folder / "crispasr.dll"))
                dll.whisper_version.restype = ctypes.c_char_p
                print("version :", dll.whisper_version().decode("ascii").lstrip("v"))
            return 0
        if args.app:
            from livetranslate.app import main as run_app
            return run_app()
        if args.first_run:
            from livetranslate.first_run import main as run_setup
            return run_setup()
        if args.asr_log_tab:
            from livetranslate.terminal_tabs import _run_asr_log_tab
            return _run_asr_log_tab(int(args.asr_log_tab[0]), args.asr_log_tab[1])
        import subprocess

        try:
            if args.server_tab:
                from livetranslate.terminal_tabs import _run_server_tab
                return _run_server_tab(int(args.server_tab[0]), args.server_tab[1])

            from livetranslate.launcher import _run_launcher
            return _run_launcher(args, entry_ns)
        except subprocess.SubprocessError as error:
            print(f"[LiveTranslate] {error}", file=sys.stderr, flush=True)
            return 1
    except OSError as error:
        print(f"[LiveTranslate] {error}", file=sys.stderr, flush=True)
        return 1

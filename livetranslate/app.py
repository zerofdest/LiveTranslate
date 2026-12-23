"""GUI process bootstrap and native model preload."""

from livetranslate.startup import (
    ENTRY_NS, StartupTrace, TranslationReadiness, collect_gui_startup,
    finish_local_trace, gui_step, mark, use_local_trace,
)

from livetranslate.config.defaults import STARTUP_CONFIG

import sys
import time
import logging
import threading
import os
from contextlib import ExitStack
from copy import deepcopy
from datetime import datetime


from livetranslate.config.settings import _load_saved_settings
from livetranslate.config.ipc import managed_request
from livetranslate.config.normalize import startup_values
from livetranslate.asr.local_settings import CRISPASR_SETTINGS
from livetranslate.asr.crispasr import ASRSettings, CrispASREngine
from livetranslate.asr.diagnostics import ASRConsole, ASRLogFilter, ASRLogFormatter, PORT_ENV as ASR_LOG_PORT
from livetranslate.translation.local.config import LOCAL_BACKEND
from livetranslate.paths import SETTINGS_FILE, LOG_DIR, initialize_layout
from livetranslate.launch_entry import LAUNCHED_ENV


def setup_logging(asr_console=None):
    log_dir = LOG_DIR
    log_dir.mkdir(parents=True, exist_ok=True)
    log_file = log_dir / f"livetrans_{datetime.now():%Y%m%d_%H%M%S}.log"

    file_handler = logging.FileHandler(log_file, encoding="utf-8")
    file_handler.setLevel(logging.DEBUG)
    console_handler = logging.StreamHandler(sys.stdout)
    console_handler.setLevel(logging.INFO)

    fmt = ASRLogFormatter()
    file_handler.setFormatter(fmt)
    console_handler.setFormatter(fmt)

    handlers = [file_handler, console_handler]
    if asr_console is not None:
        asr_console.setFormatter(fmt)
        console_handler.addFilter(ASRLogFilter())
        handlers.append(asr_console)
    logging.basicConfig(level=logging.DEBUG, handlers=handlers)

    for noisy in (
        "httpcore",
        "httpx",
        "openai",
    ):
        logging.getLogger(noisy).setLevel(logging.WARNING)

    logging.info(f"Log file: {log_file}")

    logging.getLogger().setLevel(logging.WARNING)
    logging.getLogger("LiveTranslate").setLevel(logging.DEBUG)

    _logger = logging.getLogger("LiveTranslate")

    def _excepthook(exc_type, exc_value, exc_tb):
        _logger.critical("Uncaught exception", exc_info=(exc_type, exc_value, exc_tb))
        sys.__excepthook__(exc_type, exc_value, exc_tb)

    sys.excepthook = _excepthook

    def _thread_excepthook(args):
        _logger.critical(
            f"Uncaught exception in thread {args.thread}",
            exc_info=(args.exc_type, args.exc_value, args.exc_traceback),
        )

    threading.excepthook = _thread_excepthook

    return _logger


log = logging.getLogger("LiveTranslate")


def load_config():
    return deepcopy(STARTUP_CONFIG)


def main():
    managed = bool(os.environ.get(LAUNCHED_ENV))
    if not managed and not SETTINGS_FILE.exists():
        # Direct module launches must follow the same first-run gate.
        from livetranslate.launcher import _launch
        initialize_layout()
        sys.exit(_launch(None))
    if not managed:
        use_local_trace(StartupTrace(ENTRY_NS))
    try:
        with collect_gui_startup() as publish_startup_trace:
            try:
                with ExitStack() as resources:
                    _run_app(managed, resources, publish_startup_trace)
            except Exception as error:
                mark(f"FAILED: GUI: {str(error)[:250]}")
                raise
    finally:
        if not managed:
            finish_local_trace()


def _run_app(managed, resources, publish_startup_trace):
    initialize_layout()
    asr_console = None
    if os.environ.get(ASR_LOG_PORT):
        try:
            asr_console = ASRConsole()
            asr_console.capture_native()
        except (OSError, ValueError, KeyError) as exc:
            if asr_console is not None:
                asr_console.close_capture()
            asr_console = None
            print(f"[ASR/VAD] Native log relay unavailable: {exc}", flush=True)
    if asr_console is not None:
        def close_asr_console():
            logging.getLogger().removeHandler(asr_console)
            asr_console.close_capture()

        resources.callback(close_asr_console)
    setup_logging(asr_console)
    log.info("LiveTranslate starting...")
    config = load_config()
    mark("GUI process entry", ENTRY_NS)
    mark("Minimal bootstrap imports completed", _BOOTSTRAP_IMPORTS_COMPLETED_NS)
    if managed:
        # Never fall back to disk in a managed process. A failed handshake is
        # an explicit startup failure, not an independent config generation.
        bootstrap = managed_request("bootstrap")
        saved, settings_exist = bootstrap["saved"], bootstrap["exists"]
        log.info("Received settings bootstrap from Launcher")
    else:
        settings_exist = SETTINGS_FILE.exists()
        saved = _load_saved_settings() or {}
    mark("GUI bootstrap received")
    if not settings_exist:
        raise RuntimeError("Missing committed settings; initial setup must run first")
    effective = startup_values(saved)
    mark("GUI settings normalized")

    # Start the native session before importing Qt, the UI or the pipeline.
    # The controller will adopt this session before feeding any PCM.
    preloaded = None
    try:
        native_cfg = ASRSettings.from_settings(
            effective[CRISPASR_SETTINGS], effective.get("asr_language"),
            save_asr_audio=effective.get("save_asr_audio") is True,
        )
        preloaded = CrispASREngine(native_cfg, lambda *_: None, lambda *_: None)
        def close_preload():
            if preloaded.generation is not None:
                preloaded.shutdown()

        resources.callback(close_preload)
        preloaded.start(0)
        gui_step("ASR/VAD workers launched")
    except (OSError, ValueError, TypeError) as exc:
        mark(f"FAILED: ASR configuration: {str(exc)[:250]}")
        log.error("ASR preload configuration failed: %s", exc)
    translation_readiness = TranslationReadiness(required=managed and effective.get("translation_backend") == LOCAL_BACKEND)
    resources.callback(translation_readiness.close)

    os.environ["QT_LOGGING_RULES"] = (
        "qt.text.font.db=false;qt.qpa.fonts.warning=false"
    )
    gui_step("GUI imports started")
    from livetranslate.gui import run_gui
    gui_step("GUI imports completed")
    sys.exit(run_gui(
        config, saved, managed, preloaded, translation_readiness, publish_startup_trace,
    ))


_BOOTSTRAP_IMPORTS_COMPLETED_NS = time.perf_counter_ns()

if __name__ == "__main__":
    main()

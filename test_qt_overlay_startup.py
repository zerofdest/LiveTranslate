"""Measure LiveTranslate's real GUI startup through subtitle window construction."""

import argparse
from collections import defaultdict
from copy import deepcopy
from functools import wraps
import json
from pathlib import Path
from statistics import median
import subprocess
import sys
from tempfile import TemporaryDirectory
from time import perf_counter_ns


PHASES = (
    ("QApplication", "GUI initialization started", "QApplication initialized"),
    ("Qt language", "QApplication initialized", "Qt language configured"),
    ("Application font assignment", "Qt language configured", "Application font configured"),
    ("Application icon", "Application font configured", "Application icon configured"),
    ("Effective settings", "Application icon configured", "Effective settings initialized"),
    ("Settings panel shell", "Effective settings initialized", "Settings panel initialized"),
    ("Overlay construction", "Settings panel initialized", "Overlay constructed"),
    ("Overlay first show", "Overlay show called", "Overlay initialized"),
    ("Subtitle window setup", "Overlay initialized", "Subtitle window initialized"),
    ("GUI initialization through subtitle window", "GUI initialization started", "Subtitle window initialized"),
)


class ProbeComplete(Exception):
    """Leave the GUI entry point before it initializes the audio pipeline."""


class Trace:
    def __init__(self):
        self.start = perf_counter_ns()
        self.marks = {}
        self.sections = defaultdict(list)
        self.qt_calls = defaultdict(list)
        self.active = []
        self.font_events = []

    def mark(self, name):
        self.marks[name] = (perf_counter_ns() - self.start) / 1e6

    def measure(self, records, name, function, *args, **kwargs):
        self.active.append(name)
        start = perf_counter_ns()
        try:
            return function(*args, **kwargs)
        finally:
            elapsed = (perf_counter_ns() - start) / 1e6
            self.active.pop()
            records[name].append(elapsed)

    def qt_message(self, mode, context, message):
        if context.category == "qt.text.font.db":
            if "Populating font database" in message:
                scope = self.active[-1] if self.active else "after " + next(reversed(self.marks), "entry")
                self.font_events.append(((perf_counter_ns() - self.start) / 1e6, scope, message))
        elif mode.name != "QtDebugMsg":
            print(f"Qt {mode.name}: {message}", file=sys.stderr, flush=True)

    def report(self, font_log):
        print("\nTimeline (ms from child probe entry)")
        for name, at in self.marks.items():
            print(f"  T+{at:9.3f}  {name}")

        summary = {}
        if "Overlay constructed" in self.marks:
            print("\nStartup stages (ms)")
            for name, start, end in PHASES:
                if name == "Application icon" and "Font warmup completed" in self.marks:
                    start = "Font warmup completed"
                at = self.marks[end] - self.marks[start]
                summary[name] = at
                print(f"  {at:9.3f}  {name}")
        else:
            summary.update({
                "First drawText": self.sections["Text 1: drawText"][0],
                "Second drawText": self.sections["Text 2: drawText"][0],
            })

        print("\nMeasured calls (inclusive ms; parent and child durations overlap)")
        for name, values in self.sections.items():
            print(f"  {sum(values):9.3f}  {name}  [n={len(values)}, max={max(values):.3f}]")

        if self.qt_calls:
            print("\n20 slowest Qt call sites (direct calls from the project's Python code)")
            by_max = sorted(self.qt_calls.items(), key=lambda item: max(item[1]), reverse=True)
            for name, values in by_max[:20]:
                print(f"  max {max(values):9.3f}  total {sum(values):9.3f}  n={len(values):2d}  {name}")

        if font_log:
            print("\nQt font database events")
            if not self.font_events:
                print("  No 'Populating font database' message was observed.")
            for at, scope, message in self.font_events:
                print(f"  T+{at:9.3f}  {message}  [{scope}]")
        return summary


def instrument(trace, owner, method, *, qt=False):
    original = getattr(owner, method)
    label = f"{owner.__name__}.{method}"

    @wraps(original)
    def timed(*args, **kwargs):
        if not qt:
            return trace.measure(trace.sections, label, original, *args, **kwargs)
        caller = sys._getframe(1)
        path = Path(caller.f_code.co_filename)
        if "livetranslate" not in path.parts:
            return original(*args, **kwargs)
        site = f"{label} [{type(args[0]).__name__}] at {path.name}:{caller.f_lineno}"
        return trace.measure(trace.qt_calls, site, original, *args, **kwargs)

    setattr(owner, method, timed)


def draw_text_probe(trace, family, sample, count):
    from PyQt6.QtGui import QFont, QImage, QPainter

    image = QImage(900, 120, QImage.Format.Format_ARGB32)
    image.fill(0xFFFFFFFF)
    painter = QPainter(image)
    try:
        for index in range(1, count + 1):
            font = trace.measure(trace.sections, f"Text {index}: QFont", QFont, family, 28, QFont.Weight.Bold)
            trace.measure(trace.sections, f"Text {index}: setFont", painter.setFont, font)
            trace.measure(trace.sections, f"Text {index}: drawText", painter.drawText, 10, 70, sample)
        if count > 1:
            return trace.measure(trace.sections, "Text: fontInfo", painter.fontInfo).family()
    finally:
        painter.end()


def draw_legacy_icon(trace):
    from PyQt6.QtCore import Qt
    from PyQt6.QtGui import QColor, QFont, QIcon, QPainter, QPixmap

    pixmap = QPixmap(64, 64)
    pixmap.fill(Qt.GlobalColor.transparent)
    painter = QPainter(pixmap)
    try:
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        painter.setBrush(QColor(60, 130, 240))
        painter.setPen(Qt.PenStyle.NoPen)
        painter.drawRoundedRect(4, 4, 56, 56, 12, 12)
        painter.setPen(Qt.GlobalColor.white)
        painter.setFont(QFont("Consolas", 28, QFont.Weight.Bold))
        trace.measure(trace.sections, "Legacy icon: drawText", painter.drawText,
                      pixmap.rect(), Qt.AlignmentFlag.AlignCenter, "LT")
    finally:
        painter.end()
    return QIcon(pixmap)


def profile_gui(trace, args):
    from PyQt6.QtWidgets import QLabel, QVBoxLayout, QWidget

    from livetranslate import gui
    from livetranslate.config.defaults import STARTUP_CONFIG
    from livetranslate.config.normalize import ui_font_family
    from livetranslate.config.settings import _load_saved_settings
    from livetranslate.i18n import get_lang
    from livetranslate.paths import RESOURCE_DIR
    from livetranslate.ui.widgets import drag_handle, monitor_bar

    trace.mark("LiveTranslate GUI imports completed")
    original_icon = getattr(gui, "create_app_icon", None)
    if args.case != "legacy" and (original_icon is not None or not (RESOURCE_DIR / "app_icon.png").is_file()):
        raise SystemExit("The png and prewarm cases require the static PNG version of LiveTranslate.")

    saved = trace.measure(trace.sections, "Read current user settings", _load_saved_settings) or {}
    if args.ui_lang:
        saved["ui_lang"] = args.ui_lang
    print(f"Project: {args.project}")
    print(f"UI language: {saved.get('ui_lang') or get_lang()} | UI font: {ui_font_family(saved.get('ui_font_family'))}")
    print("Scope: run_gui through subtitle window construction. No launcher, audio, or model loading.")

    targets = (
        (gui.SettingsService, ("select", "get")),
        (gui.SubtitleOverlay, ("__init__", "_setup_ui", "apply_style")),
        (drag_handle.DragHandle, ("__init__",)),
        (drag_handle._ActionButton, ("__init__",)),
        (monitor_bar.MonitorBar, ("__init__", "_update_system", "_refresh_stats")),
        (monitor_bar.VADProbabilityBar, ("__init__",)),
        (gui.SubtitleWindow, ("__init__", "_setup_ui", "_rebuild_text_widgets",
                              "_fit_height_animated", "set_click_through")),
    )
    for owner, methods in targets:
        for method in methods:
            instrument(trace, owner, method)
    for owner, methods in (
        (QVBoxLayout, ("sizeHint", "minimumSize")),
        (QWidget, ("setStyleSheet", "setFont", "setWindowFlags", "setWindowOpacity", "setGeometry")),
        (QLabel, ("setText",)),
    ):
        for method in methods:
            instrument(trace, owner, method, qt=True)

    if args.case == "legacy":
        def legacy_icon(*_args):
            return trace.measure(trace.sections, "Legacy icon creation", draw_legacy_icon, trace)

        if original_icon is None:
            gui.QIcon = legacy_icon
        else:
            gui.create_app_icon = legacy_icon
    else:
        load_icon = gui.QIcon

        def png_icon(path):
            return trace.measure(trace.sections, "PNG: QIcon(path)", load_icon, path)

        gui.QIcon = png_icon

    def mark_stage(name):
        trace.mark(name)
        if name == "Application font configured" and args.case == "prewarm":
            trace.measure(trace.sections, "Same-process text warmup",
                          draw_text_probe, trace, args.family, "LT", 1)
            trace.mark("Font warmup completed")
        if name == "Subtitle window initialized":
            raise ProbeComplete

    gui.gui_step = mark_stage
    gui.mark = mark_stage
    try:
        gui.run_gui(
            deepcopy(STARTUP_CONFIG), saved, settings_exist=True, managed=False,
            preloaded=None, translation_readiness=None, publish_startup_trace=None,
        )
    except ProbeComplete:
        return
    raise RuntimeError("Expected GUI startup milestones were not reached.")


def run_child(args):
    trace = Trace()
    try:
        from PyQt6.QtCore import PYQT_VERSION_STR, QLoggingCategory, qInstallMessageHandler, qVersion
    except ImportError as error:
        raise SystemExit(f"Use the LiveTranslate Python environment with PyQt6: {error}") from error

    print(f"Case: {args.case} | Python {sys.version.split()[0]} | PyQt {PYQT_VERSION_STR} | Qt runtime {qVersion()}")
    if args.qt_font_log:
        qInstallMessageHandler(trace.qt_message)
        QLoggingCategory.setFilterRules("qt.text.font.db.debug=true")

    if args.case == "font":
        from PyQt6.QtGui import QGuiApplication

        trace.mark("PyQt6 imports completed")
        app = trace.measure(trace.sections, "QGuiApplication", QGuiApplication, [sys.argv[0]])
        print(f"Platform: {app.platformName()} | family: {args.family!r} | sample: {args.text!r}")
        matched = draw_text_probe(trace, args.family, args.text, 2)
        print(f"Matched family: {matched!r}")
    else:
        if not (args.project / "livetranslate" / "gui.py").is_file():
            raise SystemExit("Place this script in the LiveTranslate root or pass --project PATH.")
        sys.path.insert(0, str(args.project))
        try:
            profile_gui(trace, args)
        except ImportError as error:
            raise SystemExit(f"Use the Python environment that runs LiveTranslate: {error}") from error

    summary = trace.report(args.qt_font_log)
    args.result_file.write_text(json.dumps(summary), encoding="utf-8")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--case", choices=("png", "legacy", "prewarm", "font"), default="png",
                        help="real PNG startup, old drawn icon, PNG with same-process text warmup, or standalone font probe")
    parser.add_argument("--runs", type=int, default=1, help="number of fresh Python processes")
    parser.add_argument("--project", type=Path, default=Path(__file__).resolve().parent,
                        help="LiveTranslate root (default: this script's folder)")
    parser.add_argument("--ui-lang", choices=("en", "zh", "zh_TW", "ja"),
                        help="override the saved UI language for this probe")
    parser.add_argument("--family", default="Consolas", help="font for standalone and same-process text probes")
    parser.add_argument("--text", default="Hello 012345", help="sample for the standalone font probe")
    parser.add_argument("--qt-font-log", action="store_true",
                        help="locate Qt font database population; omit for timing comparisons")
    parser.add_argument("--result-file", type=Path, help=argparse.SUPPRESS)
    args = parser.parse_args()
    args.project = args.project.resolve()
    if args.runs < 1:
        parser.error("--runs must be at least 1")
    if args.result_file:
        run_child(args)
        return 0

    print("Fresh Python processes can share OS caches. Results after the first run may be warmer.", flush=True)
    samples = defaultdict(list)
    with TemporaryDirectory(prefix="livetranslate-qt-probe-") as directory:
        result_path = Path(directory) / "run.json"
        for run in range(1, args.runs + 1):
            print(f"\n--- Fresh process {run}/{args.runs} ---", flush=True)
            command = [sys.executable, "-u", str(Path(__file__).resolve()), *sys.argv[1:],
                       "--result-file", str(result_path)]
            status = subprocess.run(command, check=False).returncode
            if status:
                return status
            for name, value in json.loads(result_path.read_text(encoding="utf-8")).items():
                samples[name].append(value)
    if args.runs > 1:
        print("\nMedian across fresh processes (ms)")
        for name, values in samples.items():
            print(f"  {median(values):9.3f}  {name}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

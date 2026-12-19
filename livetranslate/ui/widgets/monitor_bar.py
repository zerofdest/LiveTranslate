"""Audio and process activity monitor."""

import os
import psutil
from PyQt6.QtCore import QTimer, Qt, QRectF
from PyQt6.QtGui import QColor, QFont, QPainter, QPen
from PyQt6.QtWidgets import QHBoxLayout, QLabel, QProgressBar, QSizePolicy, QVBoxLayout, QWidget



_BAR_CSS_TPL = """
    QProgressBar {{
        background: rgba(255,255,255,15);
        border: 1px solid rgba(255,255,255,30);
        border-radius: 3px;
        text-align: center;
        font-size: 8pt;
        color: #aaa;
    }}
    QProgressBar::chunk {{
        background: {color};
        border-radius: 2px;
    }}
"""


class VADProbabilityBar(QWidget):
    """Native-frame probability on a linear 0–1 scale, with hysteresis markers."""

    def __init__(self, parent=None):
        super().__init__(parent)
        self.reading = None
        self.setFont(QFont("Consolas", 8))
        self.setFixedHeight(14)
        self.setMinimumWidth(104)
        self.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)
        self.setAccessibleName("VAD frame probability")

    def set_reading(self, reading):
        if self.reading == reading:
            return
        previous = self.reading
        self.reading = reading
        if reading is None:
            self.setToolTip("")
        elif previous is None or (
            previous.threshold, previous.neg_threshold, previous.status
        ) != (reading.threshold, reading.neg_threshold, reading.status):
            self.setToolTip(
                f"Silero frame probability (0–100%)\n"
                f"Orange: threshold = {reading.threshold:.1%}\n"
                f"Blue: neg_threshold = {reading.neg_threshold:.1%}\n"
                f"Detector state: {reading.status}"
            )
        self.update()

    def paintEvent(self, event):
        reading = self.reading
        if reading is None:
            return

        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        # Keep the numeric value off the scale so it never obscures a marker.
        text_width = self.fontMetrics().horizontalAdvance("100.0%") + 5
        track = QRectF(1, 1, max(1, self.width() - text_width - 3), self.height() - 2)
        painter.setPen(QPen(QColor(255, 255, 255, 30), 1))
        painter.setBrush(QColor(255, 255, 255, 15))
        painter.drawRoundedRect(track, 3, 3)

        inner = track.adjusted(1, 1, -1, -1)
        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(QColor("#dcdcaa" if reading.status == "SPEECH" else "#777d89"))
        fill = QRectF(inner)
        fill.setWidth(inner.width() * reading.probability)
        if fill.width() > 0:
            painter.drawRect(fill)

        # Draw on top of the fill, including both ends of the scale.
        # Split the line vertically when the two thresholds are identical.
        same = reading.threshold == reading.neg_threshold
        painter.setRenderHint(QPainter.RenderHint.Antialiasing, False)
        for value, color, top, bottom in (
            (reading.neg_threshold, "#79b8ff", track.top(),
             track.center().y() if same else track.bottom()),
            (reading.threshold, "#ffb454", track.center().y() if same else track.top(),
             track.bottom()),
        ):
            x = round(inner.left() + inner.width() * value)
            painter.setPen(QPen(QColor(color), 2))
            painter.drawLine(x, round(top), x, round(bottom))

        painter.setPen(QColor("#ddd"))
        painter.drawText(
            QRectF(self.width() - text_width, 0, text_width, self.height()),
            Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter,
            f"{reading.probability:.1%}",
        )


class MonitorBar(QWidget):
    """Compact system monitor displayed in the overlay."""

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setStyleSheet("background: transparent;")

        layout = QVBoxLayout(self)
        layout.setContentsMargins(8, 4, 8, 4)
        layout.setSpacing(2)

        row1 = QHBoxLayout()
        row1.setSpacing(6)

        # MIC bar (hidden when mic is disabled)
        self._mic_lbl = QLabel("MIC")
        self._mic_lbl.setFixedWidth(26)
        self._mic_lbl.setFont(QFont("Consolas", 8))
        self._mic_lbl.setStyleSheet("color: #888; background: transparent;")
        self._mic_lbl.setVisible(False)
        row1.addWidget(self._mic_lbl)

        self._mic_bar = QProgressBar()
        self._mic_bar.setRange(0, 100)
        self._mic_bar.setFixedHeight(14)
        self._mic_bar.setTextVisible(True)
        self._mic_bar.setFormat("%v%")
        self._mic_bar.setStyleSheet(_BAR_CSS_TPL.format(color="#c586c0"))
        self._mic_bar.setVisible(False)
        row1.addWidget(self._mic_bar)

        rms_lbl = QLabel("RMS:")
        rms_lbl.setFixedWidth(26)
        rms_lbl.setFont(QFont("Consolas", 8))
        rms_lbl.setStyleSheet("color: #888; background: transparent;")
        row1.addWidget(rms_lbl)

        self._rms_bar = QProgressBar()
        self._rms_bar.setRange(0, 100)
        self._rms_bar.setFixedHeight(14)
        self._rms_bar.setTextVisible(True)
        self._rms_bar.setFormat("%v%")
        self._rms_bar.setStyleSheet(_BAR_CSS_TPL.format(color="#4ec9b0"))
        row1.addWidget(self._rms_bar)

        self._vad_label = QLabel("VAD:")
        self._vad_label.setFixedWidth(26)
        self._vad_label.setFont(QFont("Consolas", 8))
        self._vad_label.setStyleSheet("color: #888; background: transparent;")
        row1.addWidget(self._vad_label)

        self._vad_bar = VADProbabilityBar()
        self._vad_label.setVisible(False)
        self._vad_bar.setVisible(False)
        row1.addWidget(self._vad_bar)

        layout.addLayout(row1)

        self._stats_label = QLabel()
        self._stats_label.setFont(QFont("Consolas", 8))
        self._stats_label.setStyleSheet("color: #888; background: transparent;")
        self._stats_label.setTextFormat(Qt.TextFormat.RichText)
        self._stats_label.setWordWrap(True)
        layout.addWidget(self._stats_label)

        self._proc = psutil.Process(os.getpid())
        self._proc.cpu_percent(interval=None)  # Prime the counter
        self._cpu = 0
        self._ram_mb = 0.0
        self._asr_device = ""
        self._asr_count = 0
        self._tl_count = 0
        self._prompt_tokens = 0
        self._completion_tokens = 0
        self._cost = 0.0

        self._sys_timer = QTimer(self)
        self._sys_timer.timeout.connect(self._update_system)
        self._sys_timer.start(1000)
        self._update_system()
        self._refresh_stats()

    def update_audio(self, rms: float, vad_reading, mic_rms=None):
        self._rms_bar.setValue(min(100, int(rms * 500)))
        show_vad = vad_reading is not None
        if self._vad_bar.isHidden() == show_vad:
            self._vad_label.setVisible(show_vad)
            self._vad_bar.setVisible(show_vad)
        self._vad_bar.set_reading(vad_reading)
        mic_active = mic_rms is not None
        if self._mic_lbl.isVisible() != mic_active:
            self._mic_lbl.setVisible(mic_active)
            self._mic_bar.setVisible(mic_active)
        if mic_active:
            self._mic_bar.setValue(min(100, int(mic_rms * 500)))

    def update_asr_device(self, device: str):
        self._asr_device = device
        self._refresh_stats()

    def update_pipeline_stats(
        self, asr_count, tl_count, prompt_tokens, completion_tokens, cost=0.0
    ):
        self._asr_count = asr_count
        self._tl_count = tl_count
        self._prompt_tokens = prompt_tokens
        self._completion_tokens = completion_tokens
        self._cost = cost
        self._refresh_stats()

    def _update_system(self):
        try:
            self._cpu = int(self._proc.cpu_percent(interval=None) / os.cpu_count())
            self._ram_mb = self._proc.memory_info().rss / 1024 / 1024
        except Exception:
            pass
        self._refresh_stats()

    def _refresh_stats(self):
        total = self._prompt_tokens + self._completion_tokens
        tokens_str = f"{total / 1000:.1f}k" if total >= 1000 else str(total)
        dev_str = ""
        if self._asr_device:
            dev_str = (
                f'<span style="color:#dcdcaa;">{self._asr_device}</span> '
                f'<span style="color:#555;">|</span> '
            )
        cost_str = ""
        if self._cost > 0:
            from livetranslate.i18n import get_lang
            symbol = "¥" if get_lang() == "zh" else "$"
            cost_str = f' <span style="color:#fa5;">{symbol}{self._cost:.4f}</span>'
        self._stats_label.setText(
            f"{dev_str}"
            f'<span style="color:#6cf;">CPU</span> {self._cpu}% '
            f'<span style="color:#6cf;">RAM</span> {self._ram_mb:.0f}MB '
            f'<span style="color:#555;">|</span> '
            f'<span style="color:#8b8;">ASR</span> {self._asr_count} '
            f'<span style="color:#db8;">TL</span> {self._tl_count} '
            f'<span style="color:#c9c;">Tok</span> {tokens_str} '
            f'<span style="color:#666;">({self._prompt_tokens}\u2191{self._completion_tokens}\u2193)</span>'
            f'{cost_str}'
        )



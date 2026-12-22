"""Exercise the replacement monitor widgets with actual Qt painting."""
from livetranslate.ui.widgets.monitor_bar import AudioLevelBar, MonitorBar, MonitorStatsBar


def test_monitor_audio_levels_and_visibility(qt):
    monitor = MonitorBar()
    try:
        assert isinstance(monitor._mic_bar, AudioLevelBar)
        assert isinstance(monitor._rms_bar, AudioLevelBar)
        assert monitor._mic_bar.isHidden()
        monitor.update_audio(0.10, None, mic_rms=0.12)
        assert monitor._rms_bar.value() == 50
        assert monitor._mic_bar.value() == 60
        assert not monitor._mic_bar.isHidden()
        monitor.show()
        qt.processEvents()
        assert not monitor._rms_bar.grab().isNull()
        assert not monitor._mic_bar.grab().isNull()
        monitor.update_audio(4, None)
        assert monitor._rms_bar.value() == 100
        assert monitor._mic_bar.isHidden()
        monitor.update_audio(-0.1, None)
        assert monitor._rms_bar.value() == 0
    finally:
        monitor.close()


def test_monitor_plain_stats_preserves_values_and_wraps(qt):
    monitor = MonitorBar()
    try:
        monitor.update_asr_device("GPU <device> 🎮")
        monitor.update_pipeline_stats(3, 2, 1000, 250, 0.0123)
        stats = monitor._stats_label
        assert isinstance(stats, MonitorStatsBar)
        assert "GPU <device> 🎮" in stats.text()
        assert "CPU" in stats.text() and "RAM" in stats.text()
        assert "ASR 3 TL 2 Tok 1.2k (1000↑250↓)" in stats.text()
        assert "0.0123" in stats.text()
        monitor.update_asr_device("")
        monitor.update_pipeline_stats(4, 3, 2, 1)
        assert "GPU" not in stats.text()
        assert "0.0123" not in stats.text()
        assert "ASR 4 TL 3 Tok 3 (2↑1↓)" in stats.text()
    finally:
        monitor.close()

    stats = MonitorStatsBar()
    try:
        stats.set_runs((("A long colored phrase " * 10, "#6cf"), ("end", "#888")))
        stats.resize(1000, stats.height())
        stats.show()
        assert not stats.grab().isNull()
        qt.processEvents()
        wide_height = stats.height()
        stats.resize(80, stats.height())
        assert not stats.grab().isNull()
        qt.processEvents()
        assert stats.height() > wide_height
        stats.resize(1000, stats.height())
        assert not stats.grab().isNull()
        qt.processEvents()
        assert stats.height() == wide_height
    finally:
        stats.close()

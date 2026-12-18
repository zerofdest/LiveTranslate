"""Headless checks of production controller and tray code without Qt/Windows."""
import queue
import threading
import unittest
from unittest.mock import Mock

from livetranslate.asr.crispasr import ASRSettings, CrispASREngine, SAMPLE_RATE
from livetranslate.asr.local_settings import CRISPASR_SETTINGS
from livetranslate.pipeline.controller import LiveTranslateApp


class LiveSettingsTest(unittest.TestCase):
    def setUp(self):
        self.app = app = object.__new__(LiveTranslateApp)
        app._config = {"audio": {"sample_rate": SAMPLE_RATE}, "asr": {"language": "ja"}}
        app._asr_lock = threading.RLock()
        app._asr = CrispASREngine(ASRSettings.from_settings({}, "ja"), Mock(), Mock())
        app._asr_generation = 7
        app._audio = Mock(source_revision=1)
        app._crispasr_audio_revision = 1
        app._overlay = None
        app._panel = None
        app._paused = False
        app._accept_asr_results = True
        app._start_crispasr_session = Mock()
        app._asr_queue = queue.Queue()
        app._process_segment_text = Mock()

    def test_controller_preserves_engine_and_generation(self):
        app = self.app
        engine = app._asr
        app._configure_crispasr({"asr_language": "en", CRISPASR_SETTINGS: {
            "max_speech": 2.5, "vad_threshold": .7, "neg_threshold": .2,
            "vad_min_silence_duration_ms": 100,
        }})
        self.assertIs(app._asr, engine)
        self.assertEqual(app._asr_generation, 7)
        self.assertEqual(engine.settings.vad_parameters, (.7, .2, 100, 2.5))
        self.assertEqual(engine.settings.language, "en")
        app._start_crispasr_session.assert_not_called()

    def test_actual_audio_source_change_still_starts_session(self):
        app = self.app
        app._audio.source_revision = 2
        app._configure_crispasr({CRISPASR_SETTINGS: {"max_speech": 2.5}})
        app._start_crispasr_session.assert_called_once_with()

    def test_queued_result_keeps_original_source_language(self):
        app = self.app
        app._on_crispasr_result(7, "old", 12, "ja")
        app._configure_crispasr({"asr_language": "en"})
        app._on_crispasr_result(7, "new", 13, "en")
        app._asr_queue.put(None)
        app._asr_loop()
        self.assertEqual([call.args for call in app._process_segment_text.call_args_list],
                         [("old", "ja", 12), ("new", "en", 13)])

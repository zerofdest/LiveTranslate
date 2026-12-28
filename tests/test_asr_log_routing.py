"""ASR recognition results stay on the main console without duplication."""
import io
import logging
import time
import unittest
from unittest.mock import Mock

from livetranslate.asr.diagnostics import ASRConsole, ASRLogFilter, ASRLogFormatter


class ASRLogRoutingTests(unittest.TestCase):
    def test_periodic_report_distinguishes_trigger_and_completion(self):
        formatter = ASRLogFormatter()
        formatter.converter = time.gmtime
        record = logging.LogRecord("LiveTranslate.ASR.CrispASR", logging.INFO,
                                   __file__, 0, "VAD trigger\nASR result\ndecision", (), None)
        record.vad_triggered_wall_time = 125.821
        record.asr_completed_wall_time = 125.878
        trigger, result, decision = formatter.format(record).splitlines()
        self.assertIn("05,821", trigger)
        self.assertIn("05,878", result)
        self.assertEqual(decision, "decision")

    def test_asr_result_and_diagnostics_route_to_distinct_consoles(self):
        main_stream = io.StringIO()
        main_handler = logging.StreamHandler(main_stream)
        main_handler.addFilter(ASRLogFilter())

        # Exercise the actual relay emit method without starting its IPC worker.
        relay = Mock(spec=ASRConsole)
        relay.format.side_effect = lambda record: record.getMessage()

        records = [
            ("LiveTranslate", "VAD segment: 1000 ms"),
            ("LiveTranslate", "CrispASR [ja] (12ms): recognized text"),
            ("LiveTranslate", "configuration warning"),
            ("LiveTranslate.ASR.CrispASR", "VAD segment: 1000 ms"),
            ("LiveTranslate.ASR.CrispASR", "VAD ASR periodic: 0–2000 ms"),
            ("LiveTranslate.ASR.CrispASR", "VAD ASR endpoint: 590–3000 ms"),
            ("LiveTranslate.ASR.Native", "native callback"),
            ("LiveTranslate", "startup trace"),
        ]
        for name, message in records:
            level = logging.WARNING if message == "configuration warning" else logging.INFO
            record = logging.LogRecord(name, level, __file__, 0, message, (), None)
            if message.startswith("VAD ASR "):
                record.show_on_main_console = True
            main_handler.handle(record)
            ASRConsole.emit(relay, record)

        self.assertEqual(main_stream.getvalue().splitlines(), [
            "VAD segment: 1000 ms", "CrispASR [ja] (12ms): recognized text",
            "configuration warning", "VAD ASR periodic: 0–2000 ms",
            "VAD ASR endpoint: 590–3000 ms", "startup trace",
        ])
        self.assertEqual([call.args[0] for call in relay.submit.call_args_list], [
            "VAD segment: 1000 ms", "VAD ASR periodic: 0–2000 ms",
            "VAD ASR endpoint: 590–3000 ms", "native callback",
        ])
        self.assertEqual([call.kwargs["fallback"] for call in relay.submit.call_args_list],
                         [True, False, False, True])

"""ASR recognition results stay on the main console without duplication."""
import io
import logging
import time
import unittest
from unittest.mock import Mock

from livetranslate.asr.diagnostics import ASRConsole, ASRLogFilter, ASRLogFormatter


class ASRLogRoutingTests(unittest.TestCase):
    def test_periodic_report_prefixes_vad_and_result_only(self):
        formatter = ASRLogFormatter()
        formatter.converter = time.gmtime
        for vad_line in ("VAD ASR periodic: 0–2000 ms", "VAD ASR endpoint (max speech): 1200–8000 ms"):
            with self.subTest(vad_line=vad_line):
                result = "CrispASR [ja] (179ms): ロルが出る。"
                decision = "VAD ASR decision (1 punctuation marks incl. virtual end): submit entire result to history"
                message = f"{vad_line}\n{result}\n{decision}"
                record = logging.LogRecord("LiveTranslate.ASR.CrispASR", logging.INFO,
                                           __file__, 0, message, (), None)
                record.vad_triggered_wall_time = 125.821
                record.asr_completed_wall_time = 125.878
                self.assertEqual(
                    formatter.format(record),
                    f"1970-01-01 00:02:05,821 [INFO] {vad_line}\n"
                    f"1970-01-01 00:02:05,878 [INFO] {result}\n{decision}",
                )

        for name, message in (
            ("LiveTranslate", "Translate (160ms): 不喜歡 Lor 嗎？"),
            ("LiveTranslate.ASR.CrispASR", "VAD segment: 1000 ms"),
        ):
            record = logging.LogRecord(name, logging.INFO, __file__, 0, message, (), None)
            self.assertEqual(formatter.format(record), f"{formatter.formatTime(record)} [INFO] {name}: {message}")

    def test_asr_result_and_diagnostics_route_to_distinct_consoles(self):
        main_stream = io.StringIO()
        main_handler = logging.StreamHandler(main_stream)
        main_handler.addFilter(ASRLogFilter())

        # Exercise the actual relay emit method without starting its IPC worker.
        relay = Mock(spec=ASRConsole)
        relay.format.side_effect = lambda record: record.getMessage()

        file_stream = io.StringIO()
        file_handler = logging.StreamHandler(file_stream)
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
            file_handler.handle(record)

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
        self.assertEqual(file_stream.getvalue().splitlines(), [line for _, message in records for line in message.splitlines()])


if __name__ == "__main__":
    unittest.main()

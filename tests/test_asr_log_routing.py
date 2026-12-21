"""ASR recognition results stay on the main console without duplication."""
import io
import logging
import unittest
from unittest.mock import Mock

from livetranslate.asr.diagnostics import ASRConsole, ASRLogFilter


class ASRLogRoutingTests(unittest.TestCase):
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
            ("LiveTranslate.ASR.Result", "recognized text"),
            ("LiveTranslate.ASR.Result", "configuration warning"),
            ("LiveTranslate.ASR.Result.Child", "result child"),
            ("LiveTranslate.ASR.CrispASR", "VAD segment: 1000 ms"),
            ("LiveTranslate.ASR.Native", "native callback"),
            ("LiveTranslate", "startup trace"),
        ]
        for name, message in records:
            level = logging.WARNING if message == "configuration warning" else logging.INFO
            record = logging.LogRecord(name, level, __file__, 0, message, (), None)
            main_handler.handle(record)
            ASRConsole.emit(relay, record)
            file_handler.handle(record)

        self.assertEqual(main_stream.getvalue().splitlines(), [
            "recognized text", "configuration warning", "result child", "startup trace",
        ])
        self.assertEqual([call.args[0] for call in relay.submit.call_args_list], [
            "VAD segment: 1000 ms", "native callback",
        ])
        self.assertEqual(file_stream.getvalue().splitlines(), [message for _, message in records])


if __name__ == "__main__":
    unittest.main()

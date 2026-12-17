# Refactor validation

The original snapshot was tested with PyQt6 in offscreen mode and a local
mock HTTP / WebSocket backend. Before restructuring: 157 tests passed and
10 failed. Eight failures expected the outdated n_predict default of 384
instead of the current implementation's 64. Two installer tests contained
contradictory assertions requiring and forbidding the same requirements
string. Those assertions were corrected without modifying inference settings.

After restructuring: 167 tests passed, 1 module skipped, and 37 unittest
subtests passed (pytest). The skipped module is the Windows-only audio
capture test module because PyAudioWPatch is unavailable on the Linux test
host. Its two mock-based tests were also run separately with a temporary
stand-in for that dependency; both passed. The GUI entrypoint imported with
the same temporary stand-in. No stand-in is included in the deliverable.

All Python modules compile, and pyflakes reports no issues in the application
package. The test suite exercises the actual Qt widgets offscreen, the PLaMo
gateway against a mock llama-server, CrispASR against a local WebSocket server,
settings transaction/rollback, the FIFO worker, and the new layout migration.

Not executed on this host: real Windows WASAPI capture, Windows Terminal
process lifecycle, PowerShell setup/release execution, real GGUF inference or
external ASR. The existing locale.getdefaultlocale deprecation warning remains.

The source archive deliberately excludes user settings, session history,
compiled glossary, virtual environment, model weights and external binaries.
The built-in local API key is a non-secret placeholder ("none").

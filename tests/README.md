# LiveTranslate regression tests

Run from the project root with the Python environment used by LiveTranslate.
Install pytest in that environment if it is not already available:

```powershell
python -m pip install pytest
python -m pytest
```

The application dependencies (NumPy, PyYAML, httpx, OpenAI, psutil, PyQt6
and PyAudioWPatch on Windows) are required. No models, GPU, real API keys,
external translation server, or active audio devices are needed for automated
tests. PLaMo integration tests start local fake HTTP servers on ephemeral ports.
On non-Windows hosts without PyAudioWPatch, conftest provides a fail-fast
device boundary; audio unit tests must explicitly mock it. Two POSIX-executable
probe tests are skipped on Windows. The manual audio capture probe is not
collected by pytest.

## Scope and ownership

| Directory | Contracts |
| --- | --- |
| unit | VAD endpoint samples and timing, native ABI wrappers, ASR model identity and defaults, request/prompt assembly, model sampling/launch matrix, paths and history |
| integration | Actual VAD/ASR worker lifecycle, FIFO segment translation and drain, Google-compatible HTTP gateway |
| ui | Actual offscreen Qt settings, commit/discard/rollback/restart signals, language controls, glossary file handling, subtitles and silent dialogs |
| manual | Real audio-device probe, run explicitly as needed |

- Use pytest as a single entry point; existing unittest-style cases work through it.
- Add model variants to the shared model matrix, not per-model test files.
- Use the session Qt fixture for new widget tests. Use temporary paths and
  patch the specific external dependency, not a recreated copy of production code.
- Do not use AST compile/exec to extract application methods. The small static
  startup and silent-dialog checks only inspect the source and do not execute it.
- Keep exact endpoint/PCM, FIFO ordering, history/glossary rollback, and
  error-handling checks. Do not add tests which only restate another test's
  assertion or compare two references to the same configurable default.
- Packaging tests for scripts absent from the supplied archive have been
  removed; the actual `_start.bat` managed entrypoint remains checked.
- Run `python -m pytest -q tests/unit`, `... tests/integration`, or `... tests/ui`
  for a focused pass. See the root CODEBASE_MAP.md for feature-specific routing.

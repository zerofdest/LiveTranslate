# LiveTranslate core regression tests

Run from the project root with the application's Python environment:

```powershell
python -m pip install pytest
python -m pytest -q
```

The application dependencies are required (NumPy, PyYAML, httpx, OpenAI, psutil,
PyQt6, and PyAudioWPatch on Windows). No GPU, model files, API keys, real
audio device, or external server is required. Tests run real production code
with deterministic substitutes only at external boundaries (native DLL,
device, model endpoint and OS process); Qt uses an offscreen display. PLaMo
requests use a real local HTTP gateway and fake llama-server on ephemeral ports.

## Core regression suite

| File | Protects against |
|---|---|
| `test_audio_asr.py` | Capture/resampling and stale audio after device switch; VAD endpoint PCM, long speech cuts, concurrent inference, live settings, native CPU/GPU acceptance, ownership and language routing |
| `test_pipeline.py` | Lost, duplicated or reordered segments; failed/extra/same-language translation blocking the queue; shutdown dropping final segments; real overlay, subtitles and transcript output |
| `test_translation.py` | OpenAI JSON/non-streaming request and error handling; Hy-MT3 raw prompt and source-only history; PLaMo PFML/Flusher HTTP, authenticated, bounded in-memory history and idempotent record retries, context toggle, committed gateway snapshots, glossary refresh, retry/partial fallback and usage; both local gateways’ HTTP success/error and prompt/usage console relay |
| `test_glossary.py` | Incorrect longest/non-overlapping matching, Unicode/original spans, duplicate terms, repeated index compilation/loading, incompatible revisions and legacy committed-data migration |
| `test_settings.py` | Invalid or unsaved settings becoming effective; failed persistence/rollback; lost external updates; unnecessary restart; shared Overlay/tray model/language catalog, selection and dispatch, shared QAction identity and toggles (including subtitle rollback, Glossary navigation/open and Quit), runtime confirmation/download retries and cancellation, version probe lifetime during Settings toggle/rebuild/widget destruction and application shutdown, shared glossary revision; lazy Settings creation from the latest committed snapshot, single committed Translator creation (no API client for local models), no-op Confirm, managed GUI bootstrap/ACK and real Qt event-loop shutdown after ASR/local translation model switches; deleted log receiver cannot break other handlers |
| `test_runtime.py` | Incorrect portable paths, model/server routing and public/private port collision; single disk read across Terminal handoff and managed restart; authenticated commit updates; missing index recovery; corrupted runtime archive replacing existing installation |

Run the startup critical-path tests without Qt, pytest, or native models with
`python -m unittest discover -s tests -p test_startup_critical_path.py -v`.

Run a single area while developing, e.g.
`python -m pytest -q tests/test_audio_asr.py`. Run the entire suite before release.

## Keep the suite small

Default to one executable scenario per important behavior or independent failure
mode. Prefer real production flows and meaningful observable results (exact
sample ranges, submitted protocol payload, output files, ordered results,
committed state), not verification of every internal method invocation.

- Add a test for a new critical workflow, a high-impact bug with a reproducible
  case, or an independent failure that is not covered by an existing scenario.
  Extend an existing scenario if it covers the same behavior and failures remain
  easy to locate.
- Do not add a new test module for a UI control, one option/default, a single model
  or quantization, language label, helper, or formatting detail. Use one
  representative case per genuinely distinct backend/contract; use concise
  parametrization only where results differ materially.
- Avoid static source-string/AST assertions, same-value comparisons, mocks of
  the algorithm under test, and multiple tests exercising the same path.
- Place new permanent regression tests in the six files above unless a genuinely
  independent critical subsystem is introduced. Run focused checks for changes
  first, then the full suite.
- A new scenario should fail if the relevant critical behavior breaks, not merely
  because implementation details or presentation change.

This is deliberately a core safety net, not exhaustive coverage. UI styling,
all menu actions, all model/provider/language combinations, individual parameter
round trips, detailed diagnostics, legacy corner cases and benchmark presentation
are not exhaustively tested. Affected functionality still needs focused manual
or temporary testing when changed.

## Required manual smoke check for release/runtime changes

Run on Windows with the actual native DLL (CPU-only and GPU-enabled releases), devices and translation models:

1. Launch `_start.bat`; verify the GUI, capture device and selected native ASR/VAD
   model load. Speak both short and long segments.
2. Switch audio devices, source language and VAD parameters; verify no stale audio
   or duplicate segments and the correct restart policy.
3. Translate a few segments via PLaMo 3, Hy-MT3 and the configured remote API;
   verify primary/extra subtitles, context and a matched glossary term.
4. Change the glossary and confirm; verify the updated term. Cancel a separate
   settings draft and verify that it does not become active.
5. Stop while a segment is processing; confirm completed transcripts and a clean
   shutdown/relaunch. Confirm source_history.txt is never recreated; context is empty on the next launch.
6. In Settings with the Log window open, switch the local translation model and Confirm; verify normal exit code 75 and automatic relaunch, then repeat by switching ASR and reselecting the existing translation model before Confirm. Reselecting only the existing translation model must not restart. Verify normal Quit also exits cleanly.
7. Compare the two Overlay selector rows with the tray menus. Switch ASR and translation models from either UI, including local/API backend changes; verify committed selection, missing-model prompts/cancellation, language capability restrictions and full/compact mode. Hover long model names to see the full selection.
8. With both local models, change context count, prompt and timeout without restarting; confirm new requests (including Flusher) see the committed values. Confirm the launcher reports only one bootstrap disk load and a managed restart keeps the committed snapshot. Verify GET/POST access logs, prompts, usage and gateway-side errors appear only in the llama.cpp tab while it is connected. Test invalid IPC/closed supervisor: settings retry rather than reload; source-history submissions retry once with the same segment ID and fail the affected translation job if unacknowledged.

It is not collected by pytest. Automated tests cannot certify model quality,
real DLL ABI compatibility, actual CPU/GPU inference or WASAPI device behavior.

### Startup diagnostics smoke check (Windows)

- With a local translation model, verify three tabs: LiveTranslate, ASR & VAD,
  and llama.cpp. With an API model, verify only the first two. ASR/VAD remain
  threads in the GUI process; the extra tab is a log receiver.
- Confirm early model/DLL validation and ASR/VAD worker events precede
  QApplication/overlay/tray readiness. VAD native model initialization waits
  for ASR's backend registration. Check that only one ASR model load takes
  place on ordinary startup, including when the configured input differs
  from the default.
- Check the sorted T+ trace and duration summary on the main tab. Inspect
  GUI imports, Qt font-family enumeration, Application font assignment, After translation client, Runtime
  ASR configuration and Transcript preference when comparing cold and warm
  launches. No transcript session files are created until there is data to save.
  Loading
  llama.cpp must not count as ready until its private /health endpoint returns
  status=ok. A missing model or occupied port must produce a FAILED event and
  no Full pipeline ready. For an API backend, client construction is the only
  readiness check (no external API probe).
- Speak during slow model loading: originals can be produced once ASR/VAD
  are ready, but GUI translation waits for local llama readiness. External
  callers get HTTP 503 while loading. Quit during loading and test a managed
  restart; no old tab or model process should survive the restart.
- Verify native DLL logs (including any direct stdout/stderr messages)
  and accepted VAD segment durations appear in ASR & VAD,
  while recognized text, normal Python logs and startup trace remain on LiveTranslate. Close
  the ASR log tab and check fallback to the main console. Check Windows native
  stdio redirection with the actual supplied DLL; fd/Win32 handle capture
  cannot guarantee interception of a DLL that uses its own private handles.

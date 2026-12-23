# LiveTranslate core regression tests

Run from the project root with the application's Python environment:

```powershell
python -m pip install pytest
python -m pytest -q
```

The application dependencies are required (NumPy, PyYAML, httpx (with socks support for SOCKS proxies), psutil,
PyQt6, and PyAudioWPatch on Windows). No GPU, model files, API keys, real
audio device, or external server is required. Tests run real production code
with deterministic substitutes only at external boundaries (native DLL,
device, model endpoint and OS process); Qt uses an offscreen display. PLaMo
requests use a real local HTTP gateway and fake llama-server on ephemeral ports.

## Core regression suite

| File | Critical behavior |
|---|---|
| `test_audio_asr.py` | Audio source isolation, VAD endpoints and segmentation, concurrent ASR, live settings, native result lifetimes and session reuse |
| `test_pipeline.py` | FIFO translation, filler filtering, shutdown drain, transcript and real subtitle/Overlay output |
| `test_translation.py` | OpenAI and both local gateways, Flusher, glossary/context snapshots, source history bounds/idempotency, request failure and readiness |
| `test_glossary.py` | Unicode and longest non-overlapping matches, persistent index reuse and revision integrity |
| `test_settings.py` | Validation, atomic commits/rollback, drafts, lazy UI/font loading, shared selectors, runtime validation and representative restart/quit paths |
| `test_runtime.py` | Verified runtime installation, backend paths and port routing, authenticated bootstrap, recovery and llama readiness |
| `test_startup_critical_path.py` | Lightweight imports, nonblocking startup diagnostics, failure reporting and lazy transcript file creation |
| `test_overlay_layout_cache.py` | Cold/warm layout consistency, full/compact controls and invalidation on environment or file changes |
| `test_monitor_bar.py` | Real glyph drawing/fallback, monitor and VAD values, text wrapping and visibility |
| `test_asr_log_routing.py` | Separation of recognition output from native diagnostics |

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
- Place new permanent regression tests in the relevant existing file unless a genuinely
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
6. In Settings, switch the local translation model and Confirm; verify normal exit code 75 and automatic relaunch, then repeat by switching ASR and reselecting the existing translation model before Confirm. Reselecting only the existing translation model must not restart. Verify normal Quit also exits cleanly.
7. Compare the two Overlay selector rows with the tray menus. Switch ASR and translation models from either UI, including local/API backend changes; verify committed selection, missing-model prompts/cancellation, language capability restrictions and full/compact mode. Hover long model names to see the full selection.
8. With both local models, change context count, prompt and timeout without restarting; confirm new requests (including Flusher) see the committed values. Confirm the launcher reports only one bootstrap disk load and a managed restart keeps the committed snapshot. Verify GET/POST access logs, prompts, usage and gateway-side errors appear only in the llama.cpp tab while it is connected. Test invalid IPC/closed supervisor: settings retry rather than reload; source-history submissions retry once with the same segment ID and fail the affected translation job if unacknowledged.

These manual checks are not collected by pytest. Automated tests cannot certify model quality,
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
  GUI imports, Application font assignment, After translation client, Runtime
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

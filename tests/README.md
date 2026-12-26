# LiveTranslate core regression tests

Run from the project root with the application's Python environment:

```powershell
python -m pip install -r requirements.txt pytest
python -m pytest -q tests
```

The application dependencies are required (NumPy, PyYAML, httpx (with socks support for SOCKS proxies), psutil and PyAudioWPatch). No GPU, model files, API keys, real
audio device, or external server is required. Tests run real production code
with deterministic substitutes only at external boundaries (native DLL,
device, model endpoint and OS process). PLaMo
requests use a real local HTTP gateway and fake llama-server on ephemeral ports.

## PyInstaller onedir

Run `python -m pytest -q tests/test_frozen_entry.py` for process roles, restart arguments and portable paths. These tests simulate the frozen interpreter.

On Windows, place `THIRD-PARTY-NOTICES.txt` beside `LiveTranslate.spec` and run `.\build_release.bat -RebuildUI` to build in a temporary environment and execute the packaged self-check. Copy the resulting folder to another writable location with spaces and Unicode in its name. From an unrelated working directory, invoke the copied `LiveTranslate.exe --check-bundle` with the full path. It should succeed without a model, an audio device or a connection to the internet and leave user data untouched.

Then start the copied executable on a machine without a Python installation. Confirm first-run cancellation, setup completion, log tabs and managed restart. Check that `data` and `models` appear beside the executable and that `_internal` stays unchanged. Repeat the device, inference and UI checks below. The self-check only verifies imports, packaged files and creation of the TLS and SOCKS client.

## Desktop tests

For focused tests, run
`python -m pytest -q tests/test_desktop_host.py tests/test_desktop_runtime.py` to exercise the desktop bridge, setup, settings and runtime.

Use `npm ci`, `npm run build` and `npm test` in `desktop/` for the renderer. On Windows run `cargo test --locked --manifest-path desktop/src-tauri/Cargo.toml` from the project root after building the renderer. For browser integration install `playwright` in the Python environment, run `python -m playwright install chromium` and then `python desktop/tests/smoke.py`. Set CHROMIUM_PATH to use an existing browser executable. The test uses a temporary settings file and a native window shim.

## Core regression suite

| File | Critical behavior |
|---|---|
| `test_audio_asr.py` | Audio source isolation, VAD endpoints and segmentation, concurrent ASR, live settings, native result lifetimes and session reuse |
| `test_capture_streaming.py` | Sample-clocked microphone, packet boundaries, anti-aliasing and device loss |
| `test_engine_lifetime.py` | Model reuse during load and inference, unbounded segment queue, empty endpoints |
| `test_pipeline.py` | FIFO translation, delayed history, filler filtering, shutdown drain and subtitle updates |
| `test_translation.py` | OpenAI and both local gateways, Flusher, glossary/context snapshots, source history bounds/idempotency, request failure and readiness |
| `test_plamo_retry.py` | Managed empty retry, per-attempt socket timeout, usage on failures and compatibility with regular JSON |
| `test_settings_recovery.py` | Read errors, startup recovery, byte-exact backups and protection against automatic writes |
| `test_settings_transactions.py` | Offline client creation, rollback, delayed launcher acknowledgements, controlled restart and glossary recovery |
| `test_glossary.py` | Unicode and longest non-overlapping matches, persistent index reuse and revision integrity |
| `test_settings.py` | Validation, draft merge, atomic commits and glossary rollback |
| `test_runtime.py` | Verified runtime installation, backend paths and port routing, authenticated bootstrap, recovery and llama readiness |
| `test_startup_critical_path.py` | Lightweight imports, nonblocking startup diagnostics, failure reporting |
| `test_desktop_host.py` | Desktop IPC, runtime validation, setup, transfer cancellation and caption state |
| `test_desktop_runtime.py` | Managed restarts, language/model switching, ordered display events and monitor throttling |
| `test_obs.py` | Independent OBS output, loopback caption snapshots, configured backgrounds, clear and restart, port conflicts |
| `test_asr_log_routing.py` | Separation of recognition output from native diagnostics |

Run the startup critical-path tests with unittest instead of pytest with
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

1. Launch `LiveTranslate.exe` for onedir or `_start.bat` for source, then verify the GUI, capture device and selected native ASR/VAD
   model load. Speak both short and long segments.
2. Switch audio devices, source language and VAD parameters; verify no stale audio
   or duplicate segments and the correct restart policy. Unplug a named device
   while idle and during speech. Verify capture pauses, the error dialog and audio settings
   open, and reconnecting and confirming resumes capture without another ASR model load.
3. Translate a few segments via PLaMo 3, Hy-MT3 and the configured remote API;
   verify primary/extra subtitles, context and a matched glossary term.
4. Change the glossary and confirm; verify the updated term. Cancel a separate
   settings draft and verify that it does not become active.
5. Stop while a segment is processing; confirm completed translations and a clean
   shutdown/relaunch. Confirm source_history.txt is never recreated; context is empty on the next launch.
6. In Settings, switch the local translation model and Confirm; verify normal exit code 75 and automatic relaunch, then repeat by switching ASR and reselecting the existing translation model before Confirm. Reselecting only the existing translation model must not restart. Verify normal Quit also exits cleanly.
7. Compare the two Overlay selector rows with the tray menus. Switch ASR and translation models from either UI, including local/API backend changes; verify committed selection, missing-model prompts/cancellation, language capability restrictions and full/compact mode. Hover long model names to see the full selection. Check that the native tick stays in the left gutter and cancelling a model change leaves the saved selection checked. Left-click the tray icon with the overlay visible, minimized and hidden. Verify minimize, restore and recovery from click-through with the taskbar icon disabled.
8. With both local models, change context count, prompt and timeout without restarting; confirm new requests (including Flusher) see the committed values. Confirm the launcher reports only one bootstrap disk load and a managed restart keeps the committed snapshot. Verify GET/POST access logs, prompts, usage and gateway-side errors appear only in the llama.cpp tab while it is connected. Test invalid IPC/closed supervisor: settings retry rather than reload; source-history submissions retry once with the same segment ID and fail the affected translation job if unacknowledged.

9. Check OBS and the desktop subtitle window during a slow or failed translation.
   Verify that only the main overlay shows the new source immediately. Both caption
   outputs must show one complete row after the last enabled language finishes.
   Test whitespace, exceptions, PLaMo retry exhaustion and clearing during a request.
   Try an occupied port and move the window. The previous URL must remain live without
   repeated warnings. Free the requested port, retry and update OBS to the new URL.

These manual checks are not collected by pytest. Automated tests cannot certify model quality,
real DLL ABI compatibility, actual CPU/GPU inference or WASAPI device behavior.

### Startup diagnostics smoke check (Windows)

- With a local translation model, verify three tabs: LiveTranslate, ASR & VAD,
  and llama.cpp. With an API model, verify only the first two. ASR/VAD remain
  threads in the GUI process; the extra tab is a log receiver.
- Confirm early model/DLL validation and ASR/VAD worker events precede
  the Tauri handshake and Vue mount. VAD native model initialization waits
  for ASR's backend registration. Check that only one ASR model load takes
  place on ordinary startup, including when the configured input differs
  from the default.
- Check the sorted T+ trace and duration summary on the main tab. Inspect
  GUI imports, Tauri process handshake, WebView2 and Vue mount, and Runtime
  ASR configuration when comparing cold and warm launches.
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

# LiveTranslate regression tests

Run from the project root with the Windows application environment.

```powershell
python -m pip install -r requirements.txt pytest
python -m pytest -q tests
```

On Linux, install `pytest numpy PyYAML "httpx[socks]" psutil` with pip.
If PyAudioWPatch is absent, `conftest.py` supplies the constants used by fake streams
and fails on unexpected device access. Windows always uses the installed binding.
The suite uses loopback sockets and fake inference backends. It needs no GPU,
model files, credentials or audio hardware.

## Focused checks

Use `python -m pytest -q tests -k "periodic or comma"` for ASR boundaries,
or pass individual files from the [codebase map](../CODEBASE_MAP.md).
Run the full suite after focused checks. Add a case for a distinct failure or
boundary and assert observable results such as PCM ranges, request payloads,
subtitle order or saved state. Share setup and avoid crossing independent options.

For renderer changes, run `npm ci`, `npm run build` and `npm test` in `desktop/`.
`caption.test.mjs` replays the same complete-caption events with desktop IDs and OBS
sequences; `obs.test.mjs` exercises the SSE renderer with that same timeline.
The Python OBS tests verify the shared module is served and clear generations survive
a coalesced stream. Avoid emitting incremental caption updates: the backend
publishes only a completed row after the requested translations have finished.
From the root on Windows, run `cargo test --locked --manifest-path desktop/src-tauri/Cargo.toml`.
For browser integration, install Playwright with pip, run `python -m playwright install chromium`
or set `CHROMIUM_PATH`, then run `python desktop/tests/smoke.py`.

## Windows release checks

1. Place `THIRD-PARTY-NOTICES.txt` beside the spec and run `.\build_release.bat -RebuildUI`.
   Copy the bundle to a writable Unicode path with spaces. From another directory,
   run the copied executable with `--check-bundle`. On a PC without Python, cancel
   and retry setup. Check that data and models stay beside the executable.
2. Test CPU and CUDA inference. Restart between bundled DLLs, `CUDA_PATH` and
   `PATH` fallback. Confirm GPU use and a single ASR load. Verify log routing
   and fallback when the ASR tab closes.
3. Speak short and long phrases. Change language, VAD and device. Disconnect
   the selected device during silence and speech, then reconnect and confirm.
   Check for missing or replayed audio.
4. Exercise PLaMo, Hy-MT, Flusher and API translation. Verify readiness during
   loading, glossary edits, cancelled drafts, context and extra targets.
   Compare OBS and desktop captions during delays, failures, clear and port conflicts.
5. Switch models from the tray and overlay. Confirm one managed restart for
   changes that require it and none for a reselected model. Quit during loading
   and inference. Check for drained results, cleared history and orphan processes.

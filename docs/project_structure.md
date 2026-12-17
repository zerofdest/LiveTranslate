# Project layout and upgrade guide

## Layout

```text
LiveTranslate/
  livetranslate/              Python application package
    __main__.py               Managed launch entrypoint
    launcher.py               Windows Terminal, optional llama-server lifecycle
    app.py                    Qt application, system tray, window lifecycle
    paths.py                  Single portable path authority
    audio/                    WASAPI audio capture
    asr/                      CrispASR WebSocket client
    pipeline/                 ASR and serial translation controller
    config/                   Committed settings, draft merge, legacy migrations
    translation/
      translator.py           Translation client and request assembly
      prompts.py              Translation profiles and prompt presets
      local/                  Model catalog, downloads, launch configuration
      plamo/                  Gateway, client, PFML3, glossary and source history
    subtitles/                Subtitle line types and defaults
    ui/                       Qt windows, styles, settings, reusable widgets
    storage/                  Atomic writes and transcript output
    resources/                Bundled defaults, locales and changelogs
  data/                       Persistent user data (created on launch)
  runtime/                    Generated session state (created on launch)
  models/                     GGUF models
  tools/                      External tools, including llama.cpp
  scripts/                    Setup, release, and manual WASAPI diagnostics
  tests/                      Unit, integration and UI regression tests
  docs/                       Developer documentation
  start.bat / install.bat     Windows entrypoints
```

Application-owned files are relative to the application root, not the current
working directory. No application data is intentionally moved to AppData.
Existing user-specified absolute paths are left unchanged; relative paths
continue to resolve from the application root.

## Upgrade

Close LiveTranslate and its managed llama-server first. Back up the existing
folder before upgrading. For a fresh install, extract the source archive and
run `install.bat` then `start.bat`. A virtual environment is not included in
the source archive.

For an in-place upgrade, copy the new source files to the existing application
root. Old Python files no longer participate in the new package entrypoint.
They can be removed after verifying the new installation. Keep all user data
and the existing model files. If using a clean directory instead, copy the
old settings, glossaries, images, models and other user data into their
corresponding relative positions, or update absolute external paths in Settings.
Recreate the environment rather than moving an existing virtual environment.

On startup:

- If `data/user_settings.json` is absent, the legacy root
  `user_settings.json` is copied into it; the original remains as a backup.
  An enabled, previously compiled glossary is migrated with the matching
  revision if its old JSON exists.
- Legacy `logs/` and `transcripts/` are moved into `data/` only when their new
  destination does not exist. If both exist, the old directory is untouched.
- The old `config.yaml`, if present, remains an optional configuration
  override for backwards compatibility. Fresh installations use the bundled
  `livetranslate/resources/config.yaml`.
- `models/` remains in the root. An existing working root `llama.cpp/` is
  recognized when `tools/llama.cpp/llama-server.exe` is absent. Custom paths
  continue to take precedence.
- Old session history is not imported. A missing compiled PLaMo glossary is
  rebuilt from the committed source when the managed PLaMo backend starts.

Generated `runtime/plamo/glossary.json` and `source_history.txt` are not source
files and should not be committed. Close the app before deleting runtime data.
The source glossaries and custom assets remain user-owned; they are not moved
automatically. Configuration files, including API credentials, stay local.

## Run and test

```cmd
.venv\Scripts\python.exe -m livetranslate
.venv\Scripts\python.exe -m pytest
```

The GUI-only entrypoint, primarily for development, is
`python -m livetranslate.app`. It does not start a managed local llama-server.
The manual audio diagnostic is `scripts/test_audio.py` (requires Windows WASAPI).

For developers, the portable release builder retains the Git archive HEAD
workflow. Commit the source changes first, then run:

```powershell
powershell.exe -NoProfile -ExecutionPolicy Bypass -File .\scripts\build_release.ps1
```

The resulting portable archive contains the package, resources and bootstrap
scripts, and bundles uv. It does not include private data, GGUF weights, old
runtime state, or the development tests. Its first start provisions Python
and client dependencies.

## Behavior-preserving boundaries

The FIFO worker, commit-only ASR and complete-response translation behavior,
PFML3 construction, model defaults, Confirm-only settings and Qt signal
connections are preserved. The main settings panel retains its coordinated
transaction methods; its UI tabs have not been rewritten into independent
controllers. The refactor is not a change to inference/sampling behavior.

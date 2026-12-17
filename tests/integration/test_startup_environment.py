from pathlib import Path


READY_MARKER = ".venv\\.livetranslate-ready"


def _read(path: str) -> str:
    return Path(path).read_text(encoding="utf-8").lower()


def test_source_launcher_rejects_an_incomplete_environment():
    launcher = _read("start.bat")

    assert READY_MARKER in launcher
    assert 'findstr /i /x /c:"crispasr"' in launcher
    assert "setup is incomplete" in launcher


def test_install_only_marks_verified_environments_ready():
    installer = _read("scripts/install.ps1")

    assert READY_MARKER in installer
    assert installer.rindex("set-content -literalpath $readymarker") > installer.rindex(
        "pip check"
    )


def test_portable_launcher_repairs_interrupted_bootstraps():
    builder = _read("scripts/bootstrap.ps1")
    launcher = _read("scripts/portable_start.bat")

    assert READY_MARKER in builder
    assert 'findstr /i /x /c:"crispasr"' in launcher
    assert "--allow-existing" in builder
    assert "pip check --python $py" in builder
    assert builder.rindex("set-content -literalpath $ready") > builder.rindex(
        "pip check --python $py"
    )


def test_packaged_launchers_use_module_entrypoints():
    for path in ("start.bat", "scripts/portable_start.bat"):
        assert "python.exe -m livetranslate" in _read(path)
    builder = _read("scripts/build_release.ps1")
    assert "@sourcepaths" in builder
    assert 'scripts\\portable_start.bat' in builder
    assert "scripts\\bootstrap.ps1" in builder
    assert "git archive" in builder

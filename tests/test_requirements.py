from pathlib import Path

import pytest


@pytest.mark.parametrize("path", ("install.ps1", "build_release.ps1"))
def test_install_entrypoint_installs_only_client_dependencies(path):
    installer = Path(path).read_text(encoding="utf-8").lower()
    assert "-r requirements-crispasr.txt" in installer
    assert "-r requirements.txt" not in installer
    assert "select installation mode" not in installer
    assert "nvidia-smi" not in installer
    assert "download.pytorch.org" not in installer
    assert "--no-deps" not in installer


def test_client_requirement_manifest():
    requirements = Path("requirements-crispasr.txt").read_text(encoding="utf-8").splitlines()
    packages = {
        line.split(">=", 1)[0].lower()
        for line in requirements if line and not line.startswith("#")
    }
    assert packages == {"numpy", "pyyaml", "httpx", "websockets", "openai", "psutil", "pyaudiowpatch", "pyqt6"}
    assert "numpy>=2.3.4,<2.6" in requirements

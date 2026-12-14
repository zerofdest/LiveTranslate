from pathlib import Path

import pytest


INSTALL_ENTRYPOINTS = ("install.ps1", "build_release.ps1")


def _requirement_lines(path: str = "requirements.txt") -> set[str]:
    return {
        line.split("#", 1)[0].strip().lower()
        for line in Path(path).read_text(encoding="utf-8").splitlines()
        if line.split("#", 1)[0].strip()
    }


def test_funasr_uses_published_dependency_metadata():
    """Install a current FunASR normally instead of copying its dependencies."""
    requirements = _requirement_lines()

    assert {
        "funasr>=1.3.28",
        "hydra-core>=1.3.2",
        "soundfile>=0.12.1",
    } <= requirements
    assert "editdistance-s>=1.0.0" not in requirements


def test_numpy_numba_versions_support_python_313_and_314_resolution():
    requirements = _requirement_lines()

    assert "numpy>=2.3.4,<2.6" in requirements
    assert "numpy>=2.3.4,<2.6" in _requirement_lines("requirements-crispasr.txt")
    assert "numba>=0.59.0" in requirements


@pytest.mark.parametrize("path", INSTALL_ENTRYPOINTS)
def test_install_entrypoint_installs_only_crispasr_client_dependencies(path: str):
    installer = Path(path).read_text(encoding="utf-8").lower()

    assert "-r requirements-crispasr.txt" in installer
    assert "-r requirements.txt" not in installer
    assert "select installation mode" not in installer
    assert "nvidia-smi" not in installer
    assert "download.pytorch.org" not in installer
    assert "--no-deps" not in installer


@pytest.mark.parametrize("path", INSTALL_ENTRYPOINTS)
def test_install_entrypoints_pin_yasbd_and_drop_pysbd(path: str):
    installer = Path(path).read_text(encoding="utf-8").lower()

    assert "yasbd-lib>=0.15,<1.0" in _requirement_lines()
    assert "requirements-crispasr.txt" in installer
    assert "install pysbd" not in installer


def test_readmes_do_not_describe_the_removed_editdistance_workaround():
    for path in (Path("README.md"), Path("README_zh.md")):
        text = path.read_text(encoding="utf-8").lower()
        assert "--no-deps" not in text
        assert "editdistance-s" not in text

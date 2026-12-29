"""Allow mocked capture tests on hosts without the Windows WASAPI binding."""
import sys
from types import ModuleType


if sys.platform != "win32":
    try:
        import pyaudiowpatch  # noqa: F401 - use the real binding when available
    except ModuleNotFoundError as exc:
        if exc.name != "pyaudiowpatch":
            raise

        def unexpected_device_access():
            raise AssertionError("Mock PyAudio before opening a device")

        audio = ModuleType("pyaudiowpatch")
        audio.PyAudio = unexpected_device_access
        audio.paFloat32 = 1
        audio.paContinue = 0
        sys.modules[audio.__name__] = audio

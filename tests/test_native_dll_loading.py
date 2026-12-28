"""Windows native loader regression tests with only OS/DLL calls substituted."""
import os
from pathlib import Path
from tempfile import TemporaryDirectory
from types import SimpleNamespace
import unittest
from unittest.mock import Mock, patch

from livetranslate.asr import native


class NativeDLLLoadingTests(unittest.TestCase):
    def setUp(self):
        self.temp = TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name).resolve()
        self.local = self.root / "CrispASR"
        self.local.mkdir()
        self.cuda = self.root / "CUDA" / "bin" / "x64"
        self.cuda.mkdir(parents=True)
        self.path = self.root / "PATH runtime"
        self.path.mkdir()
        self.unrelated = self.root / "unrelated"
        self.unrelated.mkdir()
        self.touch(self.local, *native.REQUIRED_DLLS)
        self.touch(self.local, "ggml-cuda.dll")
        self.names = ("cudart64_13.dll", "cublasLt64_13.dll", "cublas64_13.dll")
        self.cookies = {}

        def register(path):
            self.cookies[Path(path)] = Mock()
            return self.cookies[Path(path)]

        self.register = Mock(side_effect=register)
        # Keep pathlib's actual platform intact when simulating Windows on Linux.
        env = {"CUDA_PATH": str(self.root / "CUDA"), "PATH": os.pathsep.join(
            (str(self.unrelated), f'"{self.path}"', str(self.path), "", "."))}
        fake_os = SimpleNamespace(name="nt", environ=env, path=os.path, pathsep=os.pathsep,
                                  add_dll_directory=self.register)
        self.env = env
        self.enterContext(patch.object(native, "os", fake_os))
        self.load = self.enterContext(patch.object(native.C, "CDLL"))
        self.bind = self.enterContext(patch.object(native.CrispASRLibrary, "_bind_api"))

    @staticmethod
    def touch(directory, *names):
        for name in names:
            (directory / name).touch()

    def test_bundled_runtime_does_not_register_external_directories(self):
        self.touch(self.local, *self.names)
        self.touch(self.cuda, *self.names)
        self.touch(self.path, *self.names)
        library = native.CrispASRLibrary(self.local)
        self.assertEqual(list(self.cookies), [self.local])
        self.load.assert_called_once_with(str(self.local / "crispasr.dll"))
        self.assertEqual(library._dll_directories, [self.cookies[self.local]])

    def test_missing_cuda_dlls_retry_with_cuda_path_before_path(self):
        self.touch(self.cuda, *self.names)
        self.touch(self.path, *self.names, "cudart64_99.dll")
        self.load.side_effect = [FileNotFoundError("dependency"), Mock()]
        library = native.CrispASRLibrary(self.local)
        self.assertEqual(list(self.cookies), [self.local, self.cuda])
        self.assertEqual(self.load.call_count, 2)
        self.assertEqual(len(library._dll_directories), 2)
        for cookie in self.cookies.values():
            cookie.close.assert_not_called()

    def test_path_fills_missing_dependency_after_cuda_path_retry(self):
        self.touch(self.cuda, self.names[0])
        self.touch(self.path, *self.names[1:])
        self.load.side_effect = [FileNotFoundError("dependency"), FileNotFoundError("dependency"), Mock()]
        native.CrispASRLibrary(self.local)
        self.assertEqual(list(self.cookies), [self.local, self.cuda, self.path])
        self.assertEqual(self.load.call_count, 3)

    def test_path_fallback_for_lazy_backend_is_not_version_specific(self):
        # Arbitrary suffixes exercise discovery by DLL family, not CUDA version.
        self.touch(self.local, "cudart64_99.dll")
        self.touch(self.path, "cudart64_99.dll", "cublasLt64_99.dll", "cublas64_99.dll")
        self.touch(self.unrelated, "something-else.dll")
        library = native.CrispASRLibrary(self.local)
        self.assertEqual(list(self.cookies), [self.local, self.path])
        self.assertEqual(len(library._dll_directories), 2)
        self.load.assert_called_once()

    def test_failed_retry_releases_all_cookies_and_propagates_error(self):
        self.touch(self.cuda, self.names[0])
        self.touch(self.path, *self.names[1:])
        self.load.side_effect = FileNotFoundError("dependency remains missing")
        with self.assertRaisesRegex(FileNotFoundError, "dependency remains missing"):
            native.CrispASRLibrary(self.local)
        self.assertEqual(list(self.cookies), [self.local, self.cuda, self.path])
        for cookie in self.cookies.values():
            cookie.close.assert_called_once_with()

    def test_cpu_runtime_does_not_register_cuda_paths(self):
        (self.local / "ggml-cuda.dll").unlink()
        self.touch(self.cuda, *self.names)
        native.CrispASRLibrary(self.local)
        self.assertEqual(list(self.cookies), [self.local])

    def test_missing_core_runtime_is_not_replaced_from_path(self):
        (self.local / "ggml.dll").unlink()
        self.touch(self.path, "ggml.dll", *self.names)
        with self.assertRaisesRegex(FileNotFoundError, "ggml.dll"):
            native.CrispASRLibrary(self.local)
        self.register.assert_not_called()
        self.load.assert_not_called()


if __name__ == "__main__":
    unittest.main()

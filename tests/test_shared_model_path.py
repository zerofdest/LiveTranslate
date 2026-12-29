"""Shared CrispASR model folder: native settings, validation and download."""
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from livetranslate.asr.crispasr import ASRSettings
from livetranslate.asr.local_settings import CRISPASR_SETTINGS, asr_restart_key
from livetranslate.assets import ASR_DEFAULT, ASR_MODELS, VAD_DEFAULT, VAD_MODELS
from livetranslate.config.normalize import startup_values
from livetranslate.desktop import editor
from livetranslate.paths import MODEL_DIR


class SharedModelPathTests(unittest.TestCase):
    def test_only_shared_path_is_exposed_to_the_editor(self):
        raw = {"model_path": "custom-asr", "vad_model_path": "custom-vad"}
        effective = startup_values({CRISPASR_SETTINGS: raw})[CRISPASR_SETTINGS]
        self.assertEqual(effective["model_path"], "custom-asr")
        self.assertNotIn("vad_model_path", effective)
        self.assertEqual(raw["vad_model_path"], "custom-vad")

    def test_native_models_use_same_path_and_restart_identity(self):
        with TemporaryDirectory() as tmp:
            folder = Path(tmp) / "models"
            asr = {"model_path": str(folder), "vad_model_path": str(folder.parent / "retired")}
            cfg = ASRSettings.from_settings(asr, "auto")
            self.assertEqual(cfg.asr_path, folder / ASR_MODELS[ASR_DEFAULT].filename)
            silero, euphon = VAD_MODELS[VAD_DEFAULT]
            self.assertEqual(cfg.vad_path, folder / silero.filename)
            self.assertEqual(cfg.euphon_path, folder / euphon.filename)
            key = asr_restart_key({CRISPASR_SETTINGS: asr})
            self.assertEqual(key, asr_restart_key({CRISPASR_SETTINGS: {"model_path": str(folder)}}))
            self.assertNotEqual(key, asr_restart_key({CRISPASR_SETTINGS: {"model_path": str(folder.parent)}}))

    def test_unknown_vad_path_cannot_override_default_asr_location(self):
        for asr in ({"vad_model_path": "custom-vad"},
                    {"model_path": "", "vad_model_path": "custom-vad"}):
            effective = startup_values({CRISPASR_SETTINGS: asr})[CRISPASR_SETTINGS]
            self.assertEqual(effective["model_path"], "")
            self.assertNotIn("vad_model_path", effective)
            cfg = ASRSettings.from_settings(effective, "auto")
            self.assertEqual(cfg.asr_path.parent, MODEL_DIR)
            self.assertEqual(cfg.vad_path.parent, MODEL_DIR)
            self.assertEqual(cfg.euphon_path.parent, MODEL_DIR)

    def test_validation_and_downloads_share_folder_but_remain_independent(self):
        with TemporaryDirectory() as tmp:
            folder = Path(tmp) / "models"
            old = folder.parent / "old-vad"
            folder.mkdir()
            old.mkdir()
            settings = startup_values({})
            asr = settings[CRISPASR_SETTINGS]
            asr["model_path"] = str(folder)
            asr["vad_model_path"] = str(old)  # A stale field cannot override the shared path.
            asr_asset = ASR_MODELS[asr["asr_model"]]
            vad_assets = VAD_MODELS[VAD_DEFAULT]
            for asset in vad_assets:
                (old / asset.filename).touch()
            (folder / asr_asset.filename).touch()
            with patch.object(editor, "verify_model", return_value=True):
                self.assertTrue(editor.validate(settings, "asr")["asr"]["ready"])
                self.assertFalse(editor.validate(settings, "vad")["vad"]["ready"])
                transfers = []
                def install(asset, directory, *_):
                    transfers.append((asset.filename, directory))
                    (directory / asset.filename).touch()
                with patch.object(editor, "download_asset", side_effect=install):
                    downloads = editor.Downloads(lambda *_: None)
                    self.assertTrue(downloads.asset("asr", asr["asr_model"], asr["model_path"]))
                    self.assertTrue(downloads.asset("vad", VAD_DEFAULT, asr["model_path"]))
                self.assertEqual(transfers, [(asset.filename, folder) for asset in (asr_asset, *vad_assets)])
                self.assertTrue(editor.validate(settings, "vad")["vad"]["ready"])
                self.assertTrue(all((old / asset.filename).exists() for asset in vad_assets))


if __name__ == "__main__":
    unittest.main()

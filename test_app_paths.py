import os
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import app_paths


class AppPathsTests(unittest.TestCase):
    def test_source_resources_resolve_relative_to_project_files(self):
        self.assertEqual(
            app_paths.resource_path("hero_data.json"),
            Path(__file__).with_name("hero_data.json").resolve(),
        )
        self.assertEqual(
            app_paths.player_roster_path(),
            Path(__file__).with_name("player_rosters.json").resolve(),
        )

    def test_frozen_resources_use_bundle_directory(self):
        with tempfile.TemporaryDirectory() as bundle_directory:
            with patch.object(app_paths.sys, "frozen", True, create=True):
                with patch.object(
                    app_paths.sys,
                    "_MEIPASS",
                    bundle_directory,
                    create=True,
                ):
                    self.assertEqual(
                        app_paths.resource_path("hero_data.json"),
                        Path(bundle_directory) / "hero_data.json",
                    )

    def test_frozen_roster_uses_writable_windows_user_data_directory(self):
        with tempfile.TemporaryDirectory() as data_directory:
            with patch.object(app_paths.sys, "frozen", True, create=True):
                with patch.object(app_paths.sys, "platform", "win32"):
                    with patch.dict(
                        os.environ,
                        {"LOCALAPPDATA": data_directory},
                    ):
                        self.assertEqual(
                            app_paths.player_roster_path(),
                            Path(data_directory)
                            / "Team-Builder"
                            / "player_rosters.json",
                        )


if __name__ == "__main__":
    unittest.main()

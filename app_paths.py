import os
import sys
from pathlib import Path


APP_NAME = "Team-Builder"


def resource_path(filename):
    bundle_directory = getattr(sys, "_MEIPASS", None)
    if getattr(sys, "frozen", False) and bundle_directory is not None:
        base_directory = Path(bundle_directory)
    else:
        base_directory = Path(__file__).resolve().parent
    return base_directory / filename


def user_data_directory():
    if sys.platform == "win32":
        base_directory = Path(
            os.environ.get("LOCALAPPDATA")
            or Path.home() / "AppData" / "Local"
        )
    elif sys.platform == "darwin":
        base_directory = Path.home() / "Library" / "Application Support"
    else:
        base_directory = Path(
            os.environ.get("XDG_DATA_HOME")
            or Path.home() / ".local" / "share"
        )
    return base_directory / APP_NAME


def player_roster_path():
    if getattr(sys, "frozen", False):
        return user_data_directory() / "player_rosters.json"
    return Path(__file__).resolve().with_name("player_rosters.json")

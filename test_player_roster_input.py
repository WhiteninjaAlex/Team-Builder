import importlib.util
import unittest
from pathlib import Path
from unittest.mock import patch


SPEC = importlib.util.spec_from_file_location(
    "team_builder_module",
    Path(__file__).with_name("team-builder.py"),
)
if SPEC is None or SPEC.loader is None:
    raise ImportError("Could not load team-builder.py for roster input tests.")
TEAM_BUILDER = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(TEAM_BUILDER)


class PlayerRosterInputTests(unittest.TestCase):
    def test_roster_accepts_more_than_ten_entries_until_done(self):
        hero_names = [hero["name"] for hero in TEAM_BUILDER.hero_data[:11]]
        answers = [
            answer
            for hero_name in hero_names
            for answer in (hero_name, "yes")
        ]
        answers.append("DONE")

        with patch("builtins.input", side_effect=answers):
            roster = TEAM_BUILDER.collect_player_roster(1, "Flex")

        self.assertEqual(roster["heroes"], hero_names)
        players = [
            {"name": "Flex", "heroes": roster["heroes"]},
            *(
                {"name": f"Player {index}", "heroes": []}
                for index in range(2, 7)
            ),
        ]
        self.assertEqual(
            len(TEAM_BUILDER.validate_player_rosters(players)[0]["heroes"]),
            11,
        )

    def test_done_allows_an_empty_player_roster(self):
        with patch("builtins.input", side_effect=["DONE"]):
            roster = TEAM_BUILDER.collect_player_roster(1, "Flex")

        self.assertEqual(roster, {"name": "Flex", "heroes": []})


if __name__ == "__main__":
    unittest.main()

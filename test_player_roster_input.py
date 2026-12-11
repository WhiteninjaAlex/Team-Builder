import importlib.util
import io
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
    def setUp(self):
        TEAM_BUILDER.reset_input_history()

    def tearDown(self):
        TEAM_BUILDER.reset_input_history()

    def test_roster_accepts_more_than_ten_entries_until_done(self):
        hero_names = [hero["name"] for hero in TEAM_BUILDER.hero_data[:11]]
        answers = [
            answer
            for hero_name in hero_names
            for answer in (hero_name, "yes", "7")
        ]
        answers.append("DONE")

        with patch("builtins.input", side_effect=answers):
            roster = TEAM_BUILDER.collect_player_roster(1, "Flex")

        self.assertEqual(
            roster["heroes"],
            [{"hero": hero_name, "confidence": 7} for hero_name in hero_names],
        )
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

    def test_undo_rewinds_the_previous_prompt(self):
        with patch("builtins.input", side_effect=["first", "undo", "replacement"]):
            self.assertEqual(TEAM_BUILDER.get_input("Stage one"), "first")
            with self.assertRaises(TEAM_BUILDER.UndoRequested):
                TEAM_BUILDER.get_input("Stage two")
            self.assertEqual(TEAM_BUILDER.get_input("Stage one"), "replacement")

    def test_main_replays_the_builder_after_undo(self):
        hero_names = [hero["name"] for hero in TEAM_BUILDER.hero_data[:6]]
        answers = ["hero", "undo", "hero"]
        for hero_name in hero_names:
            answers.extend((hero_name, "yes"))
        answers.append("no")

        with patch("builtins.input", side_effect=answers) as input_mock:
            with patch("sys.stdout", new_callable=io.StringIO):
                TEAM_BUILDER.main()

        self.assertEqual(input_mock.call_count, len(answers))

    def test_new_player_prompt_lists_the_roster_so_far(self):
        answers = ["6"]
        for name in ("Alice", "Bob", "Cora", "Dan", "Eve", "Finn"):
            answers.extend((name, "DONE"))
        with patch("builtins.input", side_effect=answers) as input_mock:
            with patch("sys.stdout", new_callable=io.StringIO):
                TEAM_BUILDER.collect_new_player_rosters()

        prompts = [call.args[0] for call in input_mock.call_args_list]
        self.assertTrue(any("Players so far: (none)" in prompt for prompt in prompts))
        self.assertTrue(any("Players so far: Alice" in prompt for prompt in prompts))

    def test_confidence_is_validated_and_legacy_entries_remain_neutral(self):
        hero_name = TEAM_BUILDER.hero_data[0]["name"]
        players = [
            {"name": "Flex", "heroes": [hero_name]},
            *(
                {"name": f"Player {index}", "heroes": []}
                for index in range(2, 7)
            ),
        ]
        validated = TEAM_BUILDER.validate_player_rosters(players)
        self.assertEqual(
            validated[0]["heroes"],
            [{"hero": hero_name, "confidence": None}],
        )

        players[0]["heroes"] = [{"hero": hero_name, "confidence": 11}]
        with self.assertRaisesRegex(ValueError, "from 1 to 10"):
            TEAM_BUILDER.validate_player_rosters(players)


if __name__ == "__main__":
    unittest.main()

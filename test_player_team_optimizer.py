import unittest

from player_team_optimizer import canonical_role_group, recommend_team


class PlayerTeamOptimizerTests(unittest.TestCase):
    def test_accepts_2_1_3_role_layout(self):
        roles = {
            "V1": "Vanguard",
            "V2": "Vanguard",
            "D1": "Duelist",
            "S1": "Strategist",
            "S2": "Strategist",
            "S3": "Strategist",
        }
        catalog = {
            name: {"role": role, "playstyles": ["Brawl"]}
            for name, role in roles.items()
        }
        players = [
            {"name": f"Player {index}", "heroes": [hero]}
            for index, hero in enumerate(roles, start=1)
        ]
        rates = {
            hero: {"win_rate": 60.0, "matches": 500}
            for hero in roles
        }

        team = recommend_team(
            players,
            catalog,
            rates,
            "Brawl",
            allow_alternate_layouts=True,
        )

        self.assertIsNotNone(team)
        self.assertEqual(team["layout"], (2, 1, 3))
        self.assertEqual(
            [team["layout"][0], team["layout"][1], team["layout"][2]],
            [2, 1, 3],
        )

    def test_selects_distinct_players_and_heroes_for_best_role_layout(self):
        roles = {
            "V1": "Vanguard",
            "V2": "Vanguard",
            "D1": "Duelist",
            "D2": "Duelist",
            "S1": "Strategist",
            "S2": "Strategist",
        }
        catalog = {
            name: {"role": role, "playstyles": ["Brawl"]}
            for name, role in roles.items()
        }
        players = [
            {"name": "Alice", "heroes": ["V1", "D1"]},
            {"name": "Bob", "heroes": ["V2", "D1"]},
            {"name": "Cora", "heroes": ["V2"]},
            {"name": "Dan", "heroes": ["D2"]},
            {"name": "Eve", "heroes": ["S1"]},
            {"name": "Finn", "heroes": ["S2"]},
        ]
        rates = {
            "V1": {"win_rate": 60.0, "matches": 100},
            "V2": {"win_rate": 60.0, "matches": 100},
            "D1": {"win_rate": 99.0, "matches": 100},
            "D2": {"win_rate": 60.0, "matches": 100},
            "S1": {"win_rate": 60.0, "matches": 100},
            "S2": {"win_rate": 60.0, "matches": 100},
        }

        team = recommend_team(
            players,
            catalog,
            rates,
            "Brawl",
            allow_alternate_layouts=True,
        )

        self.assertIsNotNone(team)
        self.assertEqual(team["layout"], (2, 2, 2))
        self.assertEqual(len(team["picks"]), 6)
        self.assertEqual(len({pick["player"] for pick in team["picks"]}), 6)
        self.assertEqual(len({pick["hero"] for pick in team["picks"]}), 6)
        self.assertEqual(team["ranking_rate_sum"], 399.0)

    def test_uses_allowed_fallback_and_neutral_rate_for_missing_data(self):
        roles = {
            "V": "Vanguard",
            "D1": "Duelist",
            "D2": "Duelist",
            "D3": "Duelist",
            "S1": "Strategist",
            "S2": "Strategist",
        }
        catalog = {
            name: {"role": role, "playstyles": ["Brawl"]}
            for name, role in roles.items()
        }
        players = [
            {"name": f"Player {index}", "heroes": [hero]}
            for index, hero in enumerate(roles, start=1)
        ]
        rates = {
            hero: {"win_rate": 60.0, "matches": 500}
            for hero in roles
            if hero != "S2"
        }

        team = recommend_team(
            players,
            catalog,
            rates,
            "Brawl",
            allow_alternate_layouts=True,
        )

        self.assertIsNotNone(team)
        self.assertEqual(team["layout"], (1, 3, 2))
        self.assertAlmostEqual(team["average_ranking_rate"], 58.3333333333)
        missing_pick = next(pick for pick in team["picks"] if pick["hero"] == "S2")
        self.assertIsNone(missing_pick["win_rate"])
        self.assertEqual(missing_pick["ranking_rate"], 50.0)

    def test_prefers_balanced_layout_when_rates_tie(self):
        roles = {
            "V1": "Vanguard",
            "V2": "Vanguard",
            "D1": "Duelist",
            "D2": "Duelist",
            "D3": "Duelist",
            "D4": "Duelist",
            "S1": "Strategist",
            "S2": "Strategist",
        }
        catalog = {
            name: {"role": role, "playstyles": ["Brawl"]}
            for name, role in roles.items()
        }
        players = [
            {"name": "A", "heroes": ["V1", "D1"]},
            {"name": "B", "heroes": ["V2", "D2"]},
            {"name": "C", "heroes": ["D3"]},
            {"name": "D", "heroes": ["D4"]},
            {"name": "E", "heroes": ["S1"]},
            {"name": "F", "heroes": ["S2"]},
        ]
        rates = {
            hero: {"win_rate": 60.0, "matches": 500}
            for hero in roles
        }

        team = recommend_team(players, catalog, rates, "Brawl")

        self.assertIsNotNone(team)
        self.assertEqual(team["layout"], (2, 2, 2))

    def test_only_uses_2_2_2_by_default(self):
        roles = {
            "V1": "Vanguard",
            "D1": "Duelist",
            "D2": "Duelist",
            "D3": "Duelist",
            "S1": "Strategist",
            "S2": "Strategist",
        }
        catalog = {
            name: {"role": role, "playstyles": ["Brawl"]}
            for name, role in roles.items()
        }
        players = [
            {"name": f"Player {index}", "heroes": [hero]}
            for index, hero in enumerate(roles, start=1)
        ]
        rates = {
            hero: {"win_rate": 60.0, "matches": 500}
            for hero in roles
        }

        self.assertIsNone(recommend_team(players, catalog, rates, "Brawl"))

    def test_excludes_heroes_that_do_not_support_requested_playstyle(self):
        roles = {
            "V1": "Vanguard",
            "V2": "Vanguard",
            "D1": "Duelist",
            "D2": "Duelist",
            "S1": "Strategist",
            "S2": "Strategist",
        }
        catalog = {
            name: {"role": role, "playstyles": ["Brawl"]}
            for name, role in roles.items()
        }
        players = [
            {"name": f"Player {index}", "heroes": [hero]}
            for index, hero in enumerate(roles, start=1)
        ]

        self.assertIsNone(
            recommend_team(players, catalog, {}, "Poke")
        )

    def test_expands_all_role_roster_groups_to_distinct_heroes(self):
        roles = {
            "V1": "Vanguard",
            "V2": "Vanguard",
            "D1": "Duelist",
            "D2": "Duelist",
            "D3": "Duelist",
            "S1": "Strategist",
            "S2": "Strategist",
        }
        catalog = {
            name: {"role": role, "playstyles": ["Brawl"]}
            for name, role in roles.items()
        }
        players = [
            {
                "name": "DPS flex",
                "heroes": [
                    {"hero": "ALL DPS", "confidence": 10},
                    {"hero": "D3", "confidence": 1},
                ],
            },
            {
                "name": "Duelist main",
                "heroes": [{"hero": "D2", "confidence": 1}],
            },
            {
                "name": "Tank 1",
                "heroes": [{"hero": "ALL TANK", "confidence": 6}],
            },
            {
                "name": "Tank 2",
                "heroes": [{"hero": "ALL TANK", "confidence": 6}],
            },
            {
                "name": "Support 1",
                "heroes": [{"hero": "ALL SUPP", "confidence": 6}],
            },
            {
                "name": "Support 2",
                "heroes": [{"hero": "ALL SUPP", "confidence": 6}],
            },
        ]
        rates = {
            "V1": {"win_rate": 60.0, "matches": 100},
            "V2": {"win_rate": 61.0, "matches": 100},
            "D1": {"win_rate": 62.0, "matches": 100},
            "D2": {"win_rate": 70.0, "matches": 100},
            "D3": {"win_rate": 80.0, "matches": 100},
            "S1": {"win_rate": 63.0, "matches": 100},
            "S2": {"win_rate": 64.0, "matches": 100},
        }

        team = recommend_team(players, catalog, rates, "Brawl")

        self.assertIsNotNone(team)
        self.assertEqual(team["layout"], (2, 2, 2))
        self.assertEqual(len({pick["hero"] for pick in team["picks"]}), 6)
        self.assertEqual(
            next(pick["hero"] for pick in team["picks"] if pick["player"] == "DPS flex"),
            "D3",
        )
        dps_flex_pick = next(
            pick for pick in team["picks"] if pick["player"] == "DPS flex"
        )
        self.assertEqual(dps_flex_pick["confidence"], 1)
        self.assertEqual(dps_flex_pick["confidence_source"], "individual")
        self.assertEqual(dps_flex_pick["confidence_adjustment_pp"], -4.5)
        inherited_pick = next(
            pick
            for pick in team["picks"]
            if pick["role"] == "Vanguard"
            and pick["confidence_source"] == "ALL TANK"
        )
        self.assertEqual(inherited_pick["confidence"], 6)
        self.assertEqual(inherited_pick["confidence_adjustment_pp"], 0.5)
        self.assertEqual(
            canonical_role_group(" all duelists "),
            "ALL DPS",
        )
        self.assertEqual(canonical_role_group("all supports"), "ALL SUPP")
        self.assertEqual(canonical_role_group("all vanguards"), "ALL TANK")

    def test_confidence_can_outweigh_a_small_hero_win_rate_difference(self):
        roles = {
            "V1": "Vanguard",
            "V2": "Vanguard",
            "V3": "Vanguard",
            "D1": "Duelist",
            "D2": "Duelist",
            "S1": "Strategist",
            "S2": "Strategist",
        }
        catalog = {
            name: {"role": role, "playstyles": ["Brawl"]}
            for name, role in roles.items()
        }
        players = [
            {
                "name": "Flexible",
                "heroes": [
                    {"hero": "V1", "confidence": 1},
                    {"hero": "V2", "confidence": 10},
                ],
            },
            {"name": "Vanguard", "heroes": ["V3"]},
            {"name": "Duelist 1", "heroes": ["D1"]},
            {"name": "Duelist 2", "heroes": ["D2"]},
            {"name": "Strategist 1", "heroes": ["S1"]},
            {"name": "Strategist 2", "heroes": ["S2"]},
        ]
        rates = {
            "V1": {"win_rate": 55.0, "matches": 100},
            "V2": {"win_rate": 50.0, "matches": 100},
            "V3": {"win_rate": 50.0, "matches": 100},
            "D1": {"win_rate": 50.0, "matches": 100},
            "D2": {"win_rate": 50.0, "matches": 100},
            "S1": {"win_rate": 50.0, "matches": 100},
            "S2": {"win_rate": 50.0, "matches": 100},
        }

        team = recommend_team(players, catalog, rates, "Brawl")

        self.assertIsNotNone(team)
        flexible_pick = next(
            pick for pick in team["picks"] if pick["player"] == "Flexible"
        )
        self.assertEqual(flexible_pick["hero"], "V2")
        self.assertEqual(flexible_pick["ranking_rate"], 54.5)


if __name__ == "__main__":
    unittest.main()

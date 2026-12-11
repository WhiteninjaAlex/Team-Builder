import json

from app_paths import player_roster_path, resource_path
from player_team_optimizer import (
    CONFIDENCE_SPREAD_PP,
    ROSTER_ROLE_GROUPS,
    canonical_role_group,
    recommend_team,
)
from relationship_scoring import (
    counter_scores_for_team,
    relationship_weights,
    synergy_score_for_team,
    synergy_weight,
)

PLAYER_ROSTER_FILE = player_roster_path()
PLAYSTYLES = ("Brawl", "Dive", "Poke")
MAX_PLAYERS = 12

_INPUT_HISTORY = []
_INPUT_HISTORY_INDEX = 0


def normalize_name(name):
    return " ".join(name.casefold().split())


class ExitRequested(Exception):
    pass


class UndoRequested(Exception):
    pass


def reset_input_history():
    global _INPUT_HISTORY, _INPUT_HISTORY_INDEX
    _INPUT_HISTORY = []
    _INPUT_HISTORY_INDEX = 0


def get_input(prompt=""):
    global _INPUT_HISTORY_INDEX
    while True:
        if (
            _INPUT_HISTORY_INDEX < len(_INPUT_HISTORY)
            and _INPUT_HISTORY[_INPUT_HISTORY_INDEX][0] == prompt
        ):
            value = _INPUT_HISTORY[_INPUT_HISTORY_INDEX][1]
            print(f"{prompt} [undo]: {value}")
        else:
            del _INPUT_HISTORY[_INPUT_HISTORY_INDEX:]
            value = input(f"{prompt} [undo]: ")

        if value.strip().casefold() == "undo":
            if _INPUT_HISTORY_INDEX == 0:
                print("There is no earlier step to undo.")
                continue
            del _INPUT_HISTORY[_INPUT_HISTORY_INDEX - 1:]
            _INPUT_HISTORY_INDEX = 0
            raise UndoRequested

        if _INPUT_HISTORY_INDEX == len(_INPUT_HISTORY):
            _INPUT_HISTORY.append((prompt, value))
        _INPUT_HISTORY_INDEX += 1
        break

    if value.strip().casefold() == "exit":
        raise ExitRequested
    return value


def selector():
    print("Would you like to build a hero-based comp or a player-based comp?\ntype 'hero', 'player', or 'exit' to quit:")
    builder = get_input()
    while builder not in ("hero", "player"):
        print("Try again")
        builder = get_input()
    return builder


class Hero_builder:
    def __init__(self, name, aliases, role, playstyles, counters, synergies):
        self.name = name
        self.aliases = aliases
        self.role = role
        self.playstyles = playstyles
        self.counters = counters
        self.synergies = synergies

with resource_path("hero_data.json").open(encoding="utf-8") as f:
    hero_data = json.load(f)
    heroes_by_name = {}
    for entry in hero_data:
        hero = Hero_builder(
            name=entry["name"],
            aliases=entry.get("aliases", []),
            role=entry["role"],
            playstyles=entry["playstyles"],
            counters=entry["counters"],
            synergies=entry["synergies"],
        )
        for name in [hero.name, *entry.get("aliases", [])]:
            name_key = normalize_name(name)
            existing_hero = heroes_by_name.get(name_key)
            if existing_hero is not None and existing_hero is not hero:
                raise ValueError(f"Hero name or alias is ambiguous: {name}")
            heroes_by_name[name_key] = hero


def lookup_hero(prompt):
    while True:
        hero_name = get_input(prompt)
        hero = heroes_by_name.get(normalize_name(hero_name))
        if hero is None:
            print("Hero not found. Please try again.")
            continue

        while True:
            confirmation = get_input(f"Did you mean {hero.name}? (y/n): ").strip().casefold()
            if confirmation in ("y", "yes"):
                return hero
            if confirmation in ("n", "no"):
                print("Please enter the name again.")
                break
            print("Please answer y or n.")


def lookup_player_roster_entry(prompt):
    while True:
        entry_name = get_input(prompt).strip()
        if entry_name.casefold() == "done":
            return None

        role_group = canonical_role_group(entry_name)
        if role_group is not None:
            role = ROSTER_ROLE_GROUPS[role_group]
            while True:
                confirmation = get_input(
                    f"Did you mean all {role} heroes ({role_group})? (y/n): "
                ).strip().casefold()
                if confirmation in ("y", "yes"):
                    return role_group
                if confirmation in ("n", "no"):
                    print("Please enter the hero or role group again.")
                    break
                print("Please answer y or n.")
            continue

        hero = heroes_by_name.get(normalize_name(entry_name))
        if hero is None:
            print("Hero or role group not found. Please try again.")
            continue

        while True:
            confirmation = get_input(
                f"Did you mean {hero.name}? (y/n): "
            ).strip().casefold()
            if confirmation in ("y", "yes"):
                return hero.name
            if confirmation in ("n", "no"):
                print("Please enter the hero or role group again.")
                break
            print("Please answer y or n.")


def prompt_integer(prompt, minimum, maximum):
    while True:
        value = get_input(prompt).strip()
        try:
            number = int(value)
        except ValueError:
            print(f"Please enter a whole number from {minimum} to {maximum}.")
            continue
        if minimum <= number <= maximum:
            return number
        print(f"Please enter a whole number from {minimum} to {maximum}.")


def ask_yes_no(prompt, default=None):
    while True:
        answer = get_input(prompt).strip().casefold()
        if answer in ("y", "yes"):
            return True
        if answer in ("n", "no"):
            return False
        if not answer and default is not None:
            return default
        print("Please answer y or n.")


def validate_player_rosters(players):
    if not isinstance(players, list) or not 6 <= len(players) <= MAX_PLAYERS:
        raise ValueError(f"The roster file must contain 6 to {MAX_PLAYERS} players.")

    validated_players = []
    seen_player_names = set()
    for index, player in enumerate(players, start=1):
        if not isinstance(player, dict):
            raise ValueError(f"Player {index} must be an object with name and heroes.")

        name = player.get("name")
        if not isinstance(name, str) or not name.strip():
            raise ValueError(f"Player {index} must have a non-empty name.")
        name = " ".join(name.split())
        name_key = normalize_name(name)
        if name_key in seen_player_names:
            raise ValueError(f"Player name appears more than once: {name}")
        seen_player_names.add(name_key)

        hero_entries = player.get("heroes")
        if not isinstance(hero_entries, list):
            raise ValueError(f"{name} must have a list of roster entries.")

        canonical_heroes = []
        seen_heroes = set()
        for entry in hero_entries:
            if isinstance(entry, str):
                hero_name = entry
                confidence = None
            elif isinstance(entry, dict):
                hero_name = entry.get("hero")
                confidence = entry.get("confidence")
                if (
                    confidence is not None
                    and (
                        type(confidence) is not int
                        or not 1 <= confidence <= 10
                    )
                ):
                    raise ValueError(
                        f"Confidence for {name}'s {hero_name} must be an integer "
                        "from 1 to 10."
                    )
            else:
                raise ValueError(
                    f"Every roster entry for {name} must be a hero or hero object."
                )
            if not isinstance(hero_name, str):
                raise ValueError(f"Every roster entry for {name} needs a hero name.")

            role_group = canonical_role_group(hero_name)
            if role_group is not None:
                canonical_entry = role_group
            else:
                hero = heroes_by_name.get(normalize_name(hero_name))
                if hero is None:
                    raise ValueError(
                        f"Unknown hero or role group in {name}'s roster: {hero_name}"
                    )
                canonical_entry = hero.name
            if canonical_entry in seen_heroes:
                raise ValueError(
                    f"{name} has the roster entry {canonical_entry} more than once."
                )
            seen_heroes.add(canonical_entry)
            canonical_heroes.append(
                {"hero": canonical_entry, "confidence": confidence}
            )

        validated_players.append({"name": name, "heroes": canonical_heroes})

    return validated_players


def load_player_rosters():
    try:
        with PLAYER_ROSTER_FILE.open(encoding="utf-8") as roster_file:
            data = json.load(roster_file)
    except json.JSONDecodeError as error:
        raise ValueError(f"{PLAYER_ROSTER_FILE.name} contains invalid JSON.") from error

    if not isinstance(data, dict) or "players" not in data:
        raise ValueError(f"{PLAYER_ROSTER_FILE.name} must contain a 'players' list.")
    return validate_player_rosters(data["players"])


def save_player_rosters(players):
    validated_players = validate_player_rosters(players)
    PLAYER_ROSTER_FILE.parent.mkdir(parents=True, exist_ok=True)
    with PLAYER_ROSTER_FILE.open("w", encoding="utf-8") as roster_file:
        json.dump({"players": validated_players}, roster_file, indent=2)
        roster_file.write("\n")


def prompt_player_name(prompt, existing_names=(), default=None):
    existing_name_keys = {normalize_name(name) for name in existing_names}
    while True:
        name = get_input(prompt).strip()
        if not name and default is not None:
            return default
        name = " ".join(name.split())
        if not name:
            print("Player name cannot be empty.")
            continue
        if normalize_name(name) in existing_name_keys:
            print("That player name is already in the roster.")
            continue
        return name


def player_names_so_far(players):
    if not players:
        return "(none)"
    return ", ".join(player["name"] for player in players)


def collect_player_roster(player_number, name=None):
    if name is None:
        name = prompt_player_name(f"Player {player_number} name: ")

    print(
        "Rate each entry from 1 (low confidence) to 10 (high confidence). "
        "A role-group rating applies to all heroes in that group; an individual "
        "hero entry can override its group rating."
    )
    roster_entries = []
    seen_entries = set()
    while True:
        entry = lookup_player_roster_entry(
            f"Enter a hero or role group for {name} "
            "(ALL DPS, ALL SUPP, ALL TANK; DONE when finished): "
        )
        if entry is None:
            break
        if entry in seen_entries:
            print("That hero or role group is already in this roster.")
            continue
        confidence = prompt_integer(
            f"Confidence for {entry} (1-10): ",
            1,
            10,
        )
        seen_entries.add(entry)
        roster_entries.append({"hero": entry, "confidence": confidence})
    return {"name": name, "heroes": roster_entries}


def collect_new_player_rosters():
    player_count = prompt_integer(
        f"How many players are in the candidate pool? (6-{MAX_PLAYERS}): ",
        6,
        MAX_PLAYERS,
    )
    players = []
    for index in range(player_count):
        name = prompt_player_name(
            f"Players so far: {player_names_so_far(players)}\n"
            f"Player {index + 1} name: ",
            (player["name"] for player in players),
        )
        players.append(collect_player_roster(index + 1, name))
    return validate_player_rosters(players)


def modify_player_rosters(players):
    modified_players = [
        {"name": player["name"], "heroes": list(player["heroes"])}
        for player in players
    ]
    for index, player in enumerate(modified_players):
        if not ask_yes_no(f"Modify {player['name']}? (y/n): "):
            continue

        existing_names = [
            other["name"]
            for other_index, other in enumerate(modified_players)
            if other_index != index
        ]
        new_name = prompt_player_name(
            f"Player name [{player['name']}] (Enter to keep): ",
            existing_names,
            default=player["name"],
        )
        modified_players[index] = collect_player_roster(index + 1, new_name)

    while len(modified_players) < MAX_PLAYERS and ask_yes_no(
        "Add another player? (y/n): "
    ):
        name = prompt_player_name(
            f"Players so far: {player_names_so_far(modified_players)}\n"
            f"Player {len(modified_players) + 1} name: ",
            (player["name"] for player in modified_players),
        )
        modified_players.append(
            collect_player_roster(len(modified_players) + 1, name)
        )

    return validate_player_rosters(modified_players)


def get_player_rosters():
    if not PLAYER_ROSTER_FILE.exists():
        print(f"No saved roster found; creating {PLAYER_ROSTER_FILE.name}.")
        players = collect_new_player_rosters()
        save_player_rosters(players)
        return players

    while True:
        choice = get_input(
            f"Saved roster found. Choose reuse, modify, or replace "
            f"{PLAYER_ROSTER_FILE.name}: "
        ).strip().casefold()
        if choice in ("reuse", "modify", "replace"):
            break
        print("Please enter reuse, modify, or replace.")

    if choice == "reuse":
        return load_player_rosters()
    if choice == "modify":
        players = modify_player_rosters(load_player_rosters())
    else:
        players = collect_new_player_rosters()

    save_player_rosters(players)
    return players


def build_player_teams():
    allow_alternate_layouts = not ask_yes_no(
        "Would you like a 2-2-2 comp? (No allows other role layouts; "
        "press Enter for yes): ",
        default=True,
    )
    players = get_player_rosters()
    hero_catalog = {
        entry["name"]: {
            "role": entry["role"],
            "playstyles": entry["playstyles"],
        }
        for entry in hero_data
    }
    hero_win_rates = relationship_weights.get("hero_win_rates", {})

    teams = {}
    for playstyle in PLAYSTYLES:
        team = recommend_team(
            players,
            hero_catalog,
            hero_win_rates,
            playstyle,
            allow_alternate_layouts=allow_alternate_layouts,
        )
        if team is None:
            print(
                f"No valid six-player {playstyle} team could be formed "
                "from these rosters."
            )
            continue
        teams[playstyle] = team

    shared_222_players = None
    if len(teams) == len(PLAYSTYLES):
        teams_in_222 = all(team["layout"] == (2, 2, 2) for team in teams.values())
        player_sets = [
            frozenset(pick["player"] for pick in team["picks"])
            for team in teams.values()
        ]
        if teams_in_222 and len(set(player_sets)) == 1:
            shared_222_players = player_sets[0]

    if shared_222_players is not None:
        print(
            "\nShared 2-2-2 Brawl/Poke/Dive team "
            "(the same six players for all three playstyles):"
        )
        for player_name in sorted(shared_222_players, key=str.casefold):
            print(f"- {player_name}")

    for playstyle in PLAYSTYLES:
        team = teams.get(playstyle)
        if team is None:
            continue
        known_rates = sum(pick["win_rate"] is not None for pick in team["picks"])
        rated_picks = sum(pick["confidence"] is not None for pick in team["picks"])
        if shared_222_players is not None:
            print(f"\n{playstyle} 2-2-2 assignment:")
        else:
            print(
                f"\n{playstyle} team (Vanguard/Duelist/Strategist "
                f"{team['layout'][0]}-{team['layout'][1]}-{team['layout'][2]}):"
            )
        print(
            f"Average adjusted selection score: "
            f"{team['average_ranking_rate']:.2f}% "
            f"({known_rates}/6 hero rates available; {rated_picks}/6 rated)."
        )
        print(
            f"Confidence adds {CONFIDENCE_SPREAD_PP:.0f} pp across the scale "
            f"({-CONFIDENCE_SPREAD_PP / 2:+.1f} pp at 1/10 to "
            f"{CONFIDENCE_SPREAD_PP / 2:+.1f} pp at 10/10). "
            "This score is not a predicted team win rate."
        )
        for pick in team["picks"]:
            if pick["win_rate"] is None:
                rate_text = "no Season 11 GM+ rate; neutral base 50.0%"
            else:
                rate_text = (
                    f"{pick['win_rate']:.2f}% over {pick['matches']:,} matches"
                )
            if pick["confidence"] is None:
                confidence_text = "confidence unrated (no adjustment)"
            else:
                source_text = (
                    f", from {pick['confidence_source']}"
                    if pick["confidence_source"] != "individual"
                    else ""
                )
                confidence_text = (
                    f"confidence {pick['confidence']}/10 "
                    f"({pick['confidence_adjustment_pp']:+.1f} pp{source_text})"
                )
            print(
                f"- {pick['player']}: {pick['hero']} "
                f"({pick['role']}; {rate_text}; {confidence_text}; "
                f"selection score {pick['ranking_rate']:.2f}%)"
            )

        synergy_score, weighted_pairs = synergy_score_for_team(
            [pick["hero"] for pick in team["picks"]]
        )
        if weighted_pairs:
            print(
                f"Available team-up data (separate from ranking): "
                f"{synergy_score:+.1f} weighted pp across {weighted_pairs} pair(s)."
            )


def has_synergy_with(hero, other):
    return any(
        heroes_by_name.get(normalize_name(partner_name)) is other
        for partner_name in hero.synergies
    )


def run_builder():
    builder_choice = selector()
    if builder_choice == "hero":
        print("You have chosen to build a hero-based comp")

        selected_heroes = []
        selected_hero_names = set()
        for i in range(6):
            while True:
                hero = lookup_hero(f"Please enter the name of hero {i + 1}:\n")
                if hero.name in selected_hero_names:
                    print("Hero already selected. Please choose a different hero.")
                    continue
                break

            print(f"You have selected {hero.name}.")
            selected_heroes.append(hero)
            selected_hero_names.add(hero.name)

        role_counts = {"Vanguard": 0, "Strategist": 0, "Duelist": 0}
        for hero in selected_heroes:
            role_counts[hero.role] += 1
        print("You currently have:")
        for role, count in role_counts.items():
            print(f"{count} {role}(s)")

        for role in role_counts:
            if role_counts[role] < 1:
                print(f"You have no {role}s in your comp. Consider adding one for better balance.")

        hero_playstyles = {"Brawl": 0, "Poke": 0, "Dive": 0}
        for hero in selected_heroes:
            for playstyle in hero.playstyles:
                hero_playstyles[playstyle] += 1
        if any(hero_playstyles.values()):
            highest_playstyle_count = max(hero_playstyles.values())
            most_common_playstyles = [
                playstyle
                for playstyle, count in hero_playstyles.items()
                if count == highest_playstyle_count
            ]
            if len(most_common_playstyles) == 1:
                print(f"Your team is based around {most_common_playstyles[0]}.")
            else:
                print(f"Your team's most common playstyles are {', '.join(most_common_playstyles)}.")

        print(f"Your team: {', '.join(hero.name for hero in selected_heroes)}")

        counter_scores = counter_scores_for_team(
            [hero.name for hero in selected_heroes]
        )

        def counter_synergy_score(counter_name):
            counter_hero = heroes_by_name.get(normalize_name(counter_name))
            if counter_hero is None:
                return 0
            return sum(
                has_synergy_with(hero, counter_hero) or has_synergy_with(counter_hero, hero)
                for hero in selected_heroes
            )

        ranked_counters = sorted(
            counter_scores.items(),
            key=lambda item: (
                -item[1],
                counter_synergy_score(item[0]),
                item[0].casefold(),
            ),
        )
        print("Ban suggestions:")
        if ranked_counters:
            for counter, score in ranked_counters[:6]:
                print(f"- {counter} (weighted score: {score:.1f})")
        else:
            print("No ban suggestions available.")

        reported_pairs = set()
        for hero in selected_heroes:
            for partner in selected_heroes:
                if partner is not hero and has_synergy_with(hero, partner):
                    pair = tuple(sorted((hero.name, partner.name)))
                    if pair not in reported_pairs:
                        weight = synergy_weight(hero.name, partner.name)
                        if weight is None:
                            print(
                                f"{hero.name} has synergy with {partner.name} "
                                "(win-rate data unavailable)"
                            )
                        else:
                            print(
                                f"{hero.name} has synergy with {partner.name} "
                                f"({weight['teamup']} team-up: {weight['win_rate']:.1f}% "
                                f"over {weight['matches']:,} matches; "
                                f"weighted lift {weight['weighted_lift_pp']:+.1f} pp)"
                            )
                        reported_pairs.add(pair)

        if not reported_pairs:
            print("No synergies found among the selected heroes.")
        else:
            team_score, weighted_pairs = synergy_score_for_team(
                [hero.name for hero in selected_heroes]
            )
            if weighted_pairs:
                print(
                    f"Team synergy score: {team_score:+.1f} weighted pp "
                    f"across {weighted_pairs} data-backed pair(s)."
                )
            else:
                print("No team-up win-rate data available for these pairs.")

    else:
        print("You have chosen to build a player-based comp.")
        build_player_teams()


def main():
    try:
        while True:
            reset_input_history()
            while True:
                try:
                    run_builder()
                    while True:
                        restart = get_input(
                            "Would you like to restart? (y/n or exit): "
                        ).strip().casefold()
                        if restart in ("y", "yes", "n", "no"):
                            break
                        print("Please answer y or n, or type exit.")
                    break
                except UndoRequested:
                    continue
            if restart in ("n", "no"):
                break
    except ExitRequested:
        print("Exiting.")


if __name__ == "__main__":
    main()


import json

from relationship_scoring import (
    counter_scores_for_team,
    synergy_score_for_team,
    synergy_weight,
)


def normalize_name(name):
    return " ".join(name.casefold().split())


class ExitRequested(Exception):
    pass


def get_input(prompt=""):
    value = input(prompt)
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

with open("hero_data.json", "r") as f:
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
        print("The player-based team builder is a work in progress.")
        print("You have chosen to build a team-based comp.")
        player_roster = {}
        for i in range(6):
            hero = lookup_hero(f"Please enter each hero for player {i + 1}:\n")
            player_roster[i] = hero.name


def main():
    try:
        while True:
            run_builder()
            while True:
                restart = get_input("Would you like to restart? (y/n or exit): ").strip().casefold()
                if restart in ("y", "yes", "n", "no"):
                    break
                print("Please answer y or n, or type exit.")
            if restart in ("n", "no"):
                break
    except ExitRequested:
        print("Exiting.")


if __name__ == "__main__":
    main()


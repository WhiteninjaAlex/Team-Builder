import json

def selector():
    print("Would you like to build a hero-based comp or a team-based comp?\ntype 'hero' or 'team':")
    builder = input()
    while builder not in ("hero", "team"):
        print("Try again")
        builder = input()
    return builder

class Hero_builder:
    def __init__(self, name, role, playstyles, counters, synergies):
        self.name = name
        self.role = role
        self.playstyles = playstyles
        self.counters = counters
        self.synergies = synergies

with open("hero_data.json", "r") as f:
    hero_data = json.load(f)
    heroes_by_name = {entry["name"]: Hero_builder(**entry) for entry in hero_data}

builder_choice = selector()
""" Now that we have the builder choice, we can proceed with the appropriate logic based on the user's selection.
    hero builder will allow the user to select individual heroes and analyze their roles, playstyles, counters, and synergies.
    team builder will allow the user to create a team composition depending on what hero each player has selected and analyze the overall team composition for balance, counters, and synergies.
 """
if builder_choice == "hero":
    print("You have chosen to build a hero-based comp.")

    while True:
        try:
            heroes_number = int(input("How many heroes would you like to include in your comp?\n"))
            if 1 <= heroes_number <= 6:
                break
            print("Please enter a number between 1 and 6.")
        except ValueError:
            print("Please enter a whole number.")

    selected_heroes = []
    selected_hero_names = set()
    for i in range(heroes_number):
        print(f"Please enter the name of hero {i + 1}:")
        hero_name = input()
        while hero_name not in heroes_by_name or hero_name in selected_hero_names:
            if hero_name not in heroes_by_name:
                print("Hero not found. Please try again.")
            else:
                print("Hero already selected. Please choose a different hero.")
            hero_name = input()
        print(f"You have selected {hero_name}.")
        selected_heroes.append(heroes_by_name[hero_name])
        selected_hero_names.add(hero_name)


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
    print(f"Your team is based around {max(hero_playstyles, key=hero_playstyles.get)}")

    hero_counters = {}
    for hero in selected_heroes:
        for counter in hero.counters:
            if counter in hero_counters:
                hero_counters[counter] += 1
            else:
                hero_counters[counter] = 1
    print("Your team is countered by:")
    for counter, count in hero_counters.items():
        print(f"{counter}: {count} times")

    team_members = {hero.name for hero in selected_heroes}
    reported_pairs = set()

    for hero in selected_heroes:
        for partner_name in hero.synergies:
            if partner_name in team_members and partner_name != hero.name:
                pair = tuple(sorted((hero.name, partner_name)))
                if pair not in reported_pairs:
                    print(f"{hero.name} has synergy with {partner_name}")
                    reported_pairs.add(pair)

    if not reported_pairs:
        print("No synergies found among the selected heroes.")

if builder_choice == "team":
    print("You have chosen to build a team-based comp.")
    player_roster = {}
    for i in range(6):
        print(f"please enter each hero for player {i + 1}:")
        temp_hero = input()
        while temp_hero not in heroes_by_name:
            print("Hero not found. Please try again.")
            temp_hero = input()
        player_roster[i] = temp_hero


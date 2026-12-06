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
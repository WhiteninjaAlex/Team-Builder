import json
from itertools import combinations

from app_paths import resource_path

COUNTER_MIN_DIFFERENCE_PP = 4.0
CONFIDENCE_PRIOR_MATCHES = 1000

with resource_path("relationship_weights.json").open(encoding="utf-8") as data_file:
    relationship_weights = json.load(data_file)

counter_matchups = relationship_weights["matchups"]
synergy_matchups = {
    tuple(sorted(entry["heroes"])): entry
    for entry in relationship_weights["synergies"]
}


def counter_scores_for_team(selected_hero_names):
    selected_hero_names = list(selected_hero_names)
    selected_names = set(selected_hero_names)
    scores = {}

    for target_name in selected_hero_names:
        for matchup in counter_matchups.get(target_name, []):
            difference = matchup["difference_pp"]
            if difference <= COUNTER_MIN_DIFFERENCE_PP:
                continue

            counter_name = matchup["hero"]
            if counter_name in selected_names:
                continue

            matches = matchup["matches"]
            confidence = matches / (matches + CONFIDENCE_PRIOR_MATCHES)
            scores[counter_name] = scores.get(counter_name, 0) + difference * confidence

    return scores


def synergy_weight(first_hero, second_hero):
    matchup = synergy_matchups.get(tuple(sorted((first_hero, second_hero))))
    if matchup is None:
        return None

    matches = matchup["matches"]
    confidence = matches / (matches + CONFIDENCE_PRIOR_MATCHES)
    return {
        "teamup": matchup["teamup"],
        "win_rate": matchup["win_rate"],
        "matches": matches,
        "weighted_lift_pp": (matchup["win_rate"] - 50) * confidence,
    }


def synergy_score_for_team(selected_hero_names):
    total_score = 0
    weighted_pairs = 0

    for first_hero, second_hero in combinations(sorted(set(selected_hero_names)), 2):
        weight = synergy_weight(first_hero, second_hero)
        if weight is None:
            continue

        total_score += weight["weighted_lift_pp"]
        weighted_pairs += 1

    return total_score, weighted_pairs

from dataclasses import dataclass
from math import inf


TEAM_SIZE = 6
ROLE_LAYOUTS = ((2, 2, 2), (2, 1, 3), (1, 3, 2), (3, 1, 2))
ROLE_NAMES = ("Vanguard", "Duelist", "Strategist")
MISSING_HERO_WIN_RATE = 50.0
CONFIDENCE_SPREAD_PP = 9.0
ROSTER_ROLE_GROUPS = {
    "ALL DPS": "Duelist",
    "ALL SUPP": "Strategist",
    "ALL TANK": "Vanguard",
}
ROSTER_ROLE_GROUP_ALIASES = {
    "all dps": "ALL DPS",
    "all duelist": "ALL DPS",
    "all duelists": "ALL DPS",
    "all supp": "ALL SUPP",
    "all support": "ALL SUPP",
    "all supports": "ALL SUPP",
    "all strategist": "ALL SUPP",
    "all strategists": "ALL SUPP",
    "all tank": "ALL TANK",
    "all tanks": "ALL TANK",
    "all vanguard": "ALL TANK",
    "all vanguards": "ALL TANK",
}


def canonical_role_group(value):
    normalized_value = " ".join(value.casefold().split())
    return ROSTER_ROLE_GROUP_ALIASES.get(normalized_value)


@dataclass
class _Edge:
    target: int
    reverse_index: int
    capacity: int
    cost: float


def _add_edge(graph, source, target, capacity, cost):
    forward = _Edge(target, len(graph[target]), capacity, cost)
    reverse = _Edge(source, len(graph[source]), 0, -cost)
    graph[source].append(forward)
    graph[target].append(reverse)
    return forward


def _min_cost_flow(graph, source, sink, flow_limit):
    total_cost = 0.0
    flow = 0

    while flow < flow_limit:
        distances = [inf] * len(graph)
        previous = [None] * len(graph)
        distances[source] = 0.0

        for _ in range(len(graph) - 1):
            changed = False
            for node, edges in enumerate(graph):
                if distances[node] == inf:
                    continue
                for edge_index, edge in enumerate(edges):
                    if edge.capacity == 0:
                        continue
                    candidate_distance = distances[node] + edge.cost
                    if candidate_distance < distances[edge.target]:
                        distances[edge.target] = candidate_distance
                        previous[edge.target] = (node, edge_index)
                        changed = True
            if not changed:
                break

        if previous[sink] is None:
            break

        node = sink
        while node != source:
            previous_node, edge_index = previous[node]
            edge = graph[previous_node][edge_index]
            edge.capacity -= 1
            graph[node][edge.reverse_index].capacity += 1
            node = previous_node

        total_cost += distances[sink]
        flow += 1

    return flow, total_cost


def _best_team_for_layout(players, hero_catalog, hero_win_rates, playstyle, layout):
    player_options = []
    hero_names = set()

    for player in players:
        explicit_confidences = {}
        role_group_confidences = {}
        eligible_hero_names = set()
        for entry in player["heroes"]:
            if isinstance(entry, str):
                roster_name = entry
                confidence = None
            else:
                roster_name = entry["hero"]
                confidence = entry.get("confidence")

            group_role = ROSTER_ROLE_GROUPS.get(roster_name)
            if group_role is None:
                eligible_hero_names.add(roster_name)
                if confidence is not None:
                    explicit_confidences[roster_name] = confidence
            else:
                eligible_hero_names.update(
                    hero_name
                    for hero_name, hero in hero_catalog.items()
                    if hero["role"] == group_role
                )
                if confidence is not None:
                    role_group_confidences[group_role] = confidence

        options = []
        for hero_name in sorted(eligible_hero_names):
            hero = hero_catalog[hero_name]
            if playstyle not in hero["playstyles"]:
                continue

            if hero_name in explicit_confidences:
                confidence = explicit_confidences[hero_name]
                confidence_source = "individual"
            else:
                confidence = role_group_confidences.get(hero["role"])
                confidence_source = next(
                    (
                        group
                        for group, group_role in ROSTER_ROLE_GROUPS.items()
                        if group_role == hero["role"]
                        and group_role in role_group_confidences
                    ),
                    None,
                )
            confidence_adjustment = (
                ((confidence - 5.5) / 9) * CONFIDENCE_SPREAD_PP
                if confidence is not None
                else 0.0
            )
            stats = hero_win_rates.get(hero_name, {})
            win_rate = stats.get("win_rate")
            has_stats = win_rate is not None and stats.get("matches", 0) > 0
            base_rate = win_rate if has_stats else MISSING_HERO_WIN_RATE
            ranking_rate = base_rate + confidence_adjustment
            option = {
                "hero": hero_name,
                "role": hero["role"],
                "win_rate": win_rate if has_stats else None,
                "matches": stats.get("matches", 0),
                "confidence": confidence,
                "confidence_source": confidence_source,
                "confidence_adjustment_pp": confidence_adjustment,
                "base_rate": base_rate,
                "ranking_rate": ranking_rate,
                "ranking_score": round(ranking_rate * 100),
            }
            options.append(option)
            hero_names.add(hero_name)
        player_options.append(options)

    if len(hero_names) < TEAM_SIZE:
        return None

    ordered_heroes = sorted(hero_names)
    hero_indices = {name: index for index, name in enumerate(ordered_heroes)}
    source = 0
    player_start = 1
    hero_start = player_start + len(players)
    role_start = hero_start + len(ordered_heroes)
    sink = role_start + len(ROLE_NAMES)
    graph = [[] for _ in range(sink + 1)]

    for player_index in range(len(players)):
        _add_edge(graph, source, player_start + player_index, 1, 0)

    assignment_edges = []
    for player_index, options in enumerate(player_options):
        player_node = player_start + player_index
        for option in options:
            hero_node = hero_start + hero_indices[option["hero"]]
            edge = _add_edge(
                graph,
                player_node,
                hero_node,
                1,
                -option["ranking_score"],
            )
            assignment_edges.append((player_index, option, edge))

    for hero_name, hero_index in hero_indices.items():
        hero_node = hero_start + hero_index
        role_index = ROLE_NAMES.index(hero_catalog[hero_name]["role"])
        _add_edge(graph, hero_node, role_start + role_index, 1, 0)

    for role_index, required_count in enumerate(layout):
        _add_edge(graph, role_start + role_index, sink, required_count, 0)

    flow, total_cost = _min_cost_flow(graph, source, sink, TEAM_SIZE)
    if flow != TEAM_SIZE:
        return None

    picks = [
        {
            "player": players[player_index]["name"],
            **option,
        }
        for player_index, option, edge in assignment_edges
        if edge.capacity == 0
    ]
    picks.sort(key=lambda pick: pick["player"].casefold())
    return {
        "playstyle": playstyle,
        "layout": layout,
        "picks": picks,
        "ranking_rate_sum": -total_cost / 100,
        "average_ranking_rate": -total_cost / (100 * TEAM_SIZE),
    }


def recommend_team(
    players,
    hero_catalog,
    hero_win_rates,
    playstyle,
    allow_alternate_layouts=False,
):
    layouts = ROLE_LAYOUTS if allow_alternate_layouts else ((2, 2, 2),)
    recommendations = [
        team
        for layout in layouts
        if (team := _best_team_for_layout(
            players,
            hero_catalog,
            hero_win_rates,
            playstyle,
            layout,
        ))
        is not None
    ]
    if not recommendations:
        return None

    best_ranking_rate = max(
        team["ranking_rate_sum"]
        for team in recommendations
    )
    tied_teams = [
        team
        for team in recommendations
        if abs(team["ranking_rate_sum"] - best_ranking_rate) < 1e-9
    ]
    return min(
        tied_teams,
        key=lambda team: layouts.index(team["layout"]),
    )

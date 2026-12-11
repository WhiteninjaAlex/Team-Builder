# Done:
- Add a selector for building a comp based on heroes or players
- Load hero data from JSON and let the user select exactly six heroes for a comp
- Track each hero's role, playstyles, counters, and synergies
- Show role counts, the most common playstyle, and the full team once
- Show the top six matchup-weighted ban suggestions, preferring fewer team synergies and then alphabetical order for ties
- Identify synergies between heroes in the selected comp
- Identify counters
- Added an alt-name dictionary


# To Do:
- Implement strategy suggestions based on synergies and counters
- Add how-to-use instructions
- Try to improve user experience

The existing counter lists in `hero_data.json` are based on CounterWatch; weighted
ban suggestions use the matchup data described below.
Hero affinity is based on Team-ups

Currently, synergies are only based on team-ups, but will work on adding other types of synergies
Will work on differentiating between hard-counters and soft-counters
Also differentiating between main-playstyle and playstyles these heroes work with very well

`hero_data.json` reflects Season 11; see Relationship weights for the stats scopes.
hero_data.json needs to be updated every balance patch

# Player-based builder

The player builder stores a local candidate pool in `player_rosters.json` the
first time it is used. It accepts 6-12 players with no cap on roster size; enter
heroes one at a time and type `DONE` when finished adding a player's roster.
Besides individual heroes, you can enter `ALL DPS`, `ALL SUPP`, or `ALL TANK` to
include every current Duelist, Strategist, or Vanguard for that player.
Role-name forms such as `ALL DUELISTS`, `ALL SUPPORT`, and `ALL VANGUARDS` are
accepted too. Each roster entry gets a confidence rating from 1 to 10. A role
group's rating applies to its heroes unless an individual hero entry overrides
it. Confidence adjusts a hero's ranking score by 1 percentage point per scale
step: 1/10 is -4.5 pp and 10/10 is +4.5 pp relative to the published hero rate.
Older saved entries without a rating have no confidence adjustment. When a
saved roster exists, choose `reuse`, `modify`, or `replace`. You can also edit
the JSON file directly or delete it to create a fresh roster. The file is
git-ignored because it may contain player names and personal rosters.

For each of Brawl, Dive, and Poke, the builder chooses six distinct players and
six distinct eligible heroes. It maximizes the sum of confidence-adjusted
Season 11 Grandmaster+ hero win rates while meeting one of these
Vanguard/Duelist/Strategist layouts:
2-2-2, 1-3-2, or 3-1-2. The 2-2-2 layout is preferred when scores tie. Heroes
without reported data (currently including Dracula) use a neutral 50% base
before the confidence adjustment and are labeled as missing in the output.

The displayed average is an average of adjusted individual selection scores,
not a prediction of the team's win rate. Available team-up statistics are
reported separately and do not affect the optimizer's ranking.

# Relationship weights

`relationship_scoring.py` contains the optional counter and synergy scoring. Adjust
`COUNTER_MIN_DIFFERENCE_PP` or `CONFIDENCE_PRIOR_MATCHES` there to change the
counter cutoff or how strongly sample size affects the score. The source values
are kept separately in `relationship_weights.json`. Team synergy totals sum the
confidence-adjusted team-up win-rate lifts for the selected, data-backed pairs.

The matchup pages currently report a daily aggregate across Diamond, Grandmaster,
Celestial, Eternity, and One Above All; they do not provide a Season 11 GM+ filter.
The team-up win rates in the data file are filtered to Season 11 and Grandmaster+.
Dracula's team-ups were added in Season 11.5, so they have no Season 11 weights.
To remove this scoring feature, remove its import and calls in `team-builder.py`,
then remove `relationship_scoring.py` and `relationship_weights.json`.

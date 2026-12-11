# Done:
- Add a selector for building a comp based on heroes or players
- Load hero data from JSON and let the user select exactly six heroes for a comp
- Track each hero's role, playstyles, counters, and synergies
- Show role counts, the most common playstyle, and counter frequencies
- Show the top six matchup-weighted ban suggestions, preferring fewer team synergies and then alphabetical order for ties
- Identify synergies between heroes in the selected comp
- Identify counters
- Added an alt-name dictionary

# In progress:
- filling hero data into JSON

# To Do:
- Implement team-based comp building using players and their rosters
- Add player preferences and weights
- Create three teams with the most synergy: poke, dive, and brawl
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

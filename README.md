# Done:
- Add a selector for building a comp based on heroes or players
- Load hero data from jSON and let the user select heroes for a comp
- Track each hero's role, playstyles, counters, and synergies
- Show role counts, the most common playstyle, and counter frequencies
- Show the top six counter-based ban suggestions, preferring fewer team synergies and then alphabetical order for ties
- Identify synergies between heroes in the selected comp
- Identify counters
- Added an alt-name dictionnary

# In progress:
- filling hero data into jSON

# To Do:
- Implement team-based comp building using players and their rosters
- Add player preferences and weights
- Create three teams with the most synergy: poke, dive, and brawl
- Implement strategy suggestions based on synergies and counters
- Add how-to-use instructions
- Try to improve user experience

Hero counter data is based on data provided by CounterWatch
Hero affinity is based on Team-ups

Currently, synergies are only based on team-ups, but will work on adding other types of synergies
Will work on differentiating between hard-counters and soft-counters
Also differentiating between main-playstyle and playstyles these heroes work with very well

All data is up to date with season 11
hero_data.json needs to be udated every balance patch

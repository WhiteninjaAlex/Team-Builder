# To do

- Add strategy suggestions based on team synergies and counters.
- Distinguish hard counters from soft counters.
- Distinguish heroes' primary playstyles from playstyles they can also support.
- Improve command-line prompts and error messages.
- Refresh hero and statistics data for future seasons and balance patches.

---

# Simple feature list

- Choose a **hero-based** builder or a **player-based** builder.
- The hero builder analyzes six heroes and suggests counters, bans, and
  team-up synergies.
- The player builder saves a pool of 6–12 players and creates Brawl, Dive, and
  Poke lineups from their hero rosters.
- The player builder uses each player's 1–10 confidence rating along with
  Season 11 Grandmaster+ hero win rates.
- Team-up information is displayed separately; the displayed selection score
  is not a prediction of the team's actual win rate.

# How to use

If someone has given you a prebuilt executable, you can run it without
installing Python. To run the project from source or build an executable
yourself, follow the steps below.

## 1. Install Python

Install Python 3.8 or newer from [python.org](https://www.python.org/downloads/).
This project uses only Python's built-in modules, so there is no `pip install`
step.

## 2. Open the project folder

Download and unzip the project, or clone the repository. Open a terminal in the
`Team-Builder` folder—the folder containing `team-builder.py`,
`hero_data.json`, and `relationship_weights.json`.

On Windows, you can open that folder in File Explorer, click the address bar,
type `cmd`, and press Enter. On macOS or Linux, open Terminal and navigate to
the folder with `cd` (for example, `cd ~/Downloads/Team-Builder`).

## 3. Start the program

Run the command for your system:

**Windows**

```text
py team-builder.py
```

**macOS or Linux**

```text
python3 team-builder.py
```

If `py` or `python3` is not recognized, check that Python is installed. On
Windows, `python team-builder.py` may work instead.

## 4. Choose a builder

At the first prompt, type `hero` or `player` and press Enter. You can type
`exit` at a prompt to quit. After a build, answer `y` to build again or `n` to
quit.

### Hero builder

Enter six different hero names, confirming each match when asked. The program
then prints the team's roles and playstyle, the full team, ban suggestions,
and any recognized team-up synergies.

### Player builder

On first use, enter how many candidate players you have (6–12), then enter a
name for each player. For each person:

1. Enter a hero name and confirm it, or use a role shortcut:
   - `ALL DPS` / `ALL DUELISTS`
   - `ALL SUPP` / `ALL SUPPORT`
   - `ALL TANK` / `ALL VANGUARDS`
2. Enter that roster entry's confidence from 1 to 10. A role shortcut uses one
   confidence rating for its whole role; adding an individual hero lets you
   give that hero a different rating.
3. Keep entering entries, then type `DONE` to finish that player's roster.

The program creates `player_rosters.json` automatically. On later runs, choose
`reuse`, `modify`, or `replace` when asked about the saved roster. The modify
option lets you update players and add more; edit the JSON file directly if you
need to remove players or entries. This file is excluded from Git because it
may contain personal roster information.

Choose whether to use the default 2-2-2 role layout or allow alternate layouts.
The program prints one available six-player lineup for each of Brawl, Dive, and
Poke. If the roster cannot form a valid lineup for a style, it will say so.
At each prompt, type `undo` to return to the previous input step or `exit` to
quit. Each new player-name prompt lists the players already entered.

## Optional: build a standalone executable

The project includes `Team-Builder.spec` for PyInstaller. Build on the same
operating system you plan to use the executable on. For a Windows `.exe`, run
these commands in the project folder on Windows:

```text
py -m pip install pyinstaller
py -m PyInstaller --clean --noconfirm Team-Builder.spec
```

The executable will be created at `dist/TeamBuilder.exe`. Python and PyInstaller
are needed on the build computer only; people running the executable do not
need Python installed. For macOS or Linux, run the same build commands on that
operating system; those builds will not be Windows `.exe` files.

---

# Detailed feature list

## Hero-based builder

- Loads canonical hero names, aliases, roles, playstyles, counters, and
  synergies from `hero_data.json`.
- Requires six distinct heroes and shows the role counts and most common
  playstyle(s).
- Lists the selected team once, then gives up to six weighted ban suggestions.
- Lists team-up synergies and available win-rate information for those pairs.
- Ban scores combine matchup differences above the 4 percentage-point cutoff
  with sample-size confidence. Ties prefer counters with fewer listed team
  synergies, then sort alphabetically.

## Player-based builder

- Saves 6–12 candidate players locally. Rosters have no fixed size; enter
  entries until `DONE`.
- Accepts individual heroes and role-wide shortcuts. Role shortcuts expand to
  all heroes of that role in the current `hero_data.json`.
- Collects a 1–10 confidence rating for every newly entered roster entry.
  Confidence 1 adjusts a hero's score by -4.5 percentage points; confidence 10
  adjusts it by +4.5 points. Each step changes the score by one point.
- A role-group rating applies to all heroes in that group. An individually
  entered hero's rating overrides the group rating for that hero.
- Older saved roster entries without a confidence rating receive no confidence
  adjustment until they are edited.
- Builds separate Brawl, Dive, and Poke lineups with six distinct players and
  six distinct heroes. The default layout is 2-2-2. Players can opt in to
  alternate Vanguard/Duelist/Strategist layouts: 2-1-3, 1-3-2, or 3-1-2.
- If the Brawl, Dive, and Poke 2-2-2 lineups use the same six players, the
  program shows them together as one shared 2-2-2 team and lists each style's
  hero assignments. If the player sets differ, the styles remain separate.
- Maximizes the total of each selected hero's Season 11 Grandmaster+ win rate
  plus that player's confidence adjustment. A missing hero win rate uses a
  neutral 50% base before confidence is applied.
- Shows the data rate, confidence rating and adjustment, selection score, and
  any available team-up data. Team-up data does not affect this optimizer.
  Selection scores and averages are not estimates of actual team win rate.

## Data sources and limitations

- Hero names, aliases, roles, playstyles, counter lists, and synergies are in
  `hero_data.json`. The hero roster reflects Season 11 and needs maintenance
  after balance changes.
- Hero win rates and team-up win rates in `relationship_weights.json` use the
  Season 11 Grandmaster+ competitive filters. Hero win rates exclude mirror
  matches. These are stored snapshots, not live data.
- The matchup pages used for counter data report a daily aggregate across
  Diamond, Grandmaster, Celestial, Eternity, and One Above All. They do not
  provide a strict Season 11 GM+ filter, so counter data has a different scope
  from the win-rate and team-up data.
- Dracula's Season 11 hero win rate has no matches, so the player builder uses
  a neutral 50% base. Dracula's team-ups were introduced in Season 11.5 and
  therefore have no Season 11 team-up statistics.
- Team-up scores are based on sample-size-adjusted win-rate lifts for available
  pairs. They are reported as supporting information, not treated as a
  prediction of the full team's performance.

## Project files and customization

- `team-builder.py` contains the command-line interface and roster workflow.
- `app_paths.py` resolves bundled resources and the persistent roster location.
- `player_team_optimizer.py` contains the player lineup optimizer.
- `Team-Builder.spec` tells PyInstaller to bundle the required JSON data files
  and keep the program in console mode.
- `relationship_scoring.py` contains counter and synergy weighting. Adjust
  `COUNTER_MIN_DIFFERENCE_PP` or `CONFIDENCE_PRIOR_MATCHES` to change the
  counter cutoff or the effect of sample size.
- `relationship_weights.json` contains the matchup, team-up, and hero win-rate
  snapshots and their source notes.
- `player_rosters.json` is created locally on first use and is git-ignored.
  Source runs keep it beside the project. Packaged Windows builds store it in
  `%LOCALAPPDATA%\Team-Builder`; packaged macOS and Linux builds use their
  standard per-user application data directories.
- Run the automated tests from the project folder with
  `python -m unittest discover`.

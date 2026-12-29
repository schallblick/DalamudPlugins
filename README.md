# schallblick's Dalamud Plugin Repository

Custom [Dalamud](https://dalamud.dev/) plugin repository for **Final Fantasy XIV** (API 15 / .NET 10).

## How to Install in FFXIV

1. In-game, type `/xlsettings`.
2. Go to the **Experimental** tab.
3. Under **Custom Plugin Repositories**, paste this URL and click **+**:
   ```
   https://raw.githubusercontent.com/schallblick/DalamudPlugins/main/pluginmaster.json
   ```
4. Click **Save**, open `/xlplugins`, and search for **VisiBiS** or **VisiGate**.
   - To try upcoming pre-release builds (`v*-testing.*`), enable **Get plugin testing builds** on the plugin in `/xlplugins`.

## Included Plugins

| Plugin | Command | Description | Source |
| --- | --- | --- | --- |
| **VisiBiS** | `/visibis` (`/bis`) | In-game Best-in-Slot gearset browser (The Balance, XIVGear, Etro), slot-by-slot Meld Guide, prioritized Next Upgrades with vendor map flag/teleport, and exportable Materia Shopping List (Allagan Tools IPC & Teamcraft). | [schallblick/VisiBiS](https://github.com/schallblick/VisiBiS) |
| **VisiGate** | `/visigate` (`/gate`) | One-stop checklist of FFXIV endgame dungeons, trials, raids, and Duty Roulettes with unlock quest chains, questgiver teleport, and high-end iLvl readiness (pairs with VisiBiS over IPC). | [schallblick/VisiGate](https://github.com/schallblick/VisiGate) |

## Automation

`pluginmaster.json` is generated automatically by [scripts/generate_pluginmaster.py](scripts/generate_pluginmaster.py) via GitHub Actions from the official GitHub Releases of each plugin repository listed in [plugins.json](plugins.json).

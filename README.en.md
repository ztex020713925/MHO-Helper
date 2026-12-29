# MHO Helper

[繁體中文](README.md) · **English** · [日本語](README.ja.md)

An unofficial Windows overlay for **Monster Hunter Outlanders**. Press **F9** to see how your Visage stats rolled, which sets a monster can drop, and how much each Visage costs to equip.

> **Playing on a phone? Mirror the game to a Windows 10 or 11 PC (64-bit) first.** The overlay appears only on your PC. The app uses Traditional Chinese. Recognition has only been tested with the game set to Traditional Chinese.

## Mirror your screen

- **Android** — Use [scrcpy](https://github.com/Genymobile/scrcpy) over USB or Wi-Fi.
- **iPhone or iPad** — Run an AirPlay receiver such as [AirServer](https://www.airserver.com/WindowsDesktop) on your PC. Connect both devices to the same Wi-Fi network, then choose [Screen Mirroring](https://support.apple.com/en-us/102661) in Control Center.

If you can already see the game in a window on your PC, skip this step.

## Start with F9

Choose the ZIP with **Player** in its name under [Releases](https://github.com/ztex020713925/MHO-Helper/releases). It includes the recognition data and set icons. You don't need to install Python. The `Source code` archive lacks the recognition data.

1. Extract the entire ZIP, keep the `runtime` folder in place, and open `MHO_Helper.exe`.
2. Switch to the game or mirror window. Press **F9** to start reading that window. Press **F9** again to stop.

Keep the window in front and unobstructed. The Player build processes frames locally without saving or uploading them. If F9 is unavailable, select the window in MHO Helper and click **開始標記** (Start).

## Read your Visage stats

On **Superior** (gold) Visages at **Lv. 1** or **Lv. 10**, the outline and dot next to each of the two stats show its roll. The tool leaves uncertain readings unmarked.

**MHO Helper color key**　🟡 Highest　🟢 High　🟠 Medium　🔴 Low　🔵 Fixed value

![Four Visages in Traditional Chinese. On the third card, Tobi-Kadachi, +3.62% is the highest roll and +1.75% is the lowest.](docs/images/grades.png)

## Check drops on the map

In **Monster Intel** and **Area Ecology**, icons above a monster show the possible Visage sets. The number at the bottom right is the Visage's **Cost**.

![Monster Intel with set icons above the monsters and Cost 3 or Cost 4 below](docs/images/map.png)

## Check your friends' monsters

Open **Friends**. The **Ecological Intel** column shows set icons next to each monster.

![The Friends screen with set icons beside the monsters and player details hidden](docs/images/friends.png)

Icons and data come from [MHFG](https://www.mhfg.quest/visages/), [MHO Hub](https://mhohub.com/visages/), and in-game screenshots. Images and trademarks belong to their respective owners.

[Game terminology and sources](docs/TERMINOLOGY.md) · [Developer guide (Traditional Chinese)](docs/DEVELOPMENT.md)

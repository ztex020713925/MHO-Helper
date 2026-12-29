# MHO Helper

[繁體中文](README.md) · **English** · [日本語](README.ja.md)

An unofficial Windows overlay for **Monster Hunter Outlanders**. See how your Visage stats rolled, which sets a monster can drop, and how much each Visage costs to equip.

> **Before downloading, mirror the game from your phone to a window on your PC.** You'll need Windows 10 22H2 or Windows 11 (x64) and your own mirroring software. The overlay appears only on the PC.

## [Download the Beta 5 Player ZIP for Windows x64](https://github.com/ztex020713925/MHO-Helper/releases/download/v0.1.0-beta.5/MHO-Helper-0.1.0-beta.5-Player-win-x64.zip)

The ZIP includes all recognition data and set icons. You don't need Python or the source code. [Release notes and SHA-256](https://github.com/ztex020713925/MHO-Helper/releases/tag/v0.1.0-beta.5)

1. Right-click the downloaded ZIP and choose **Extract All**.
2. Open the extracted folder and double-click **`MHO_Helper.exe`**. Keep the `runtime` folder next to it.
3. Switch to the mirror window. Press **F9** to read the active window. Press **F9** again to stop.

To try it out, open **Monster Intel** on the map and look for set icons above the monsters. Keep the mirror window in front and the game unobstructed.

<details>
<summary>Need a screen mirroring tool?</summary>

- **Android** — Use [scrcpy](https://github.com/Genymobile/scrcpy) over USB or Wi-Fi.
- **iPhone or iPad** — Run an AirPlay receiver such as [AirServer](https://www.airserver.com/WindowsDesktop) on your PC. Connect both devices to the same Wi-Fi network, then choose [Screen Mirroring](https://support.apple.com/en-us/102661) in Control Center.

</details>

<details>
<summary>No marks after pressing F9?</summary>

- Open only one copy of MHO Helper. If F9 is unavailable, select the mirror window and click **Start overlay**. To stop, restore MHO Helper from the taskbar and click **Stop overlay**.
- Only the screens below show marks. If some marks are missing in the four-card view, widen the game image to at least 900 pixels.
- If you see a missing file error, extract the entire ZIP again and start the app from the extracted folder.

</details>

Choose Traditional Chinese, English or Japanese in the top-right menu. Game recognition is automatic. English and Japanese support is experimental for Visages and the map. Friends requires the game to be in Traditional Chinese. The Player build processes frames locally without saving or uploading them.

## Read your Visage stats

On **Superior** (gold) Visages at **Lv. 1** or **Lv. 10**, the outline and dot next to each of the two stats show its roll. The tool leaves uncertain readings unmarked.

**English cards** — Long stat names such as `Ultimate Charge Rate` can wrap, moving percentages or cutting them off. The overlay skips affected values, so one or both stats may be unmarked.

**MHO Helper color key**　🟡 Highest　🟢 High　🟠 Medium　🔴 Low　🔵 Fixed value

![Four Visages in Traditional Chinese. On the third card, Tobi-Kadachi, +3.62% is the highest roll and +1.75% is the lowest.](docs/images/grades.png)

## Check drops on the map

In **Monster Intel** and **Area Ecology**, icons above a monster show the possible Visage sets. The number at the bottom right is the Visage's **Cost**.

![Monster Intel with set icons above the monsters and Cost 3 or Cost 4 below](docs/images/map.png)

## Check your friends' monsters

With the game in Traditional Chinese, open **Friends**. The **Ecological Intel** column shows set icons next to each monster.

![The Friends screen with set icons beside the monsters and player details hidden](docs/images/friends.png)

Icons and data come from [MHFG](https://www.mhfg.quest/visages/), [MHO Hub](https://mhohub.com/visages/), and in-game screenshots. Images and trademarks belong to their respective owners.

[Game terminology and sources](docs/TERMINOLOGY.md) · [Developer guide](docs/DEVELOPMENT.en.md)

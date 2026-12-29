# MHO Helper

[繁體中文](README.md) · **English** · [日本語](README.ja.md)

An unofficial Windows overlay for **Monster Hunter Outlanders**. Press **F9** to see how your Visage stats rolled, which sets a monster can drop, and how much each Visage costs to equip.

> **Playing on a phone? Mirror the game to a Windows 10 or 11 PC (64-bit) first.** The overlay appears only on your PC. The public Beta 4 build has a Traditional Chinese interface and only reads the game in Traditional Chinese.

**[Download the Beta 4 Player ZIP for Windows x64](https://github.com/ztex020713925/MHO-Helper/releases/download/v0.1.0-beta.4/MHO-Helper-0.1.0-beta.4-Player-win-x64.zip)** · [Release notes and SHA-256](https://github.com/ztex020713925/MHO-Helper/releases/tag/v0.1.0-beta.4)

<details>
<summary>Need a screen mirroring tool?</summary>

- **Android** — Use [scrcpy](https://github.com/Genymobile/scrcpy) over USB or Wi-Fi.
- **iPhone or iPad** — Run an AirPlay receiver such as [AirServer](https://www.airserver.com/WindowsDesktop) on your PC. Connect both devices to the same Wi-Fi network, then choose [Screen Mirroring](https://support.apple.com/en-us/102661) in Control Center.

</details>

## Beta 5 local preview (unreleased)

- The interface defaults to your Windows language. Choose Traditional Chinese, English or Japanese in the app. Game recognition works independently of this setting.
- Experimental English and Japanese support covers **Superior Visages** at **Lv. 1** and **Lv. 10**, **Monster Intel** and **Area Ecology**. **Friends** still requires the game to be in Traditional Chinese.
- On English cards, long stat names such as `Ultimate Charge Rate` can wrap, moving percentages or cutting them off. The overlay skips affected values, so one or both stats may be unmarked.

## Start with F9

The Player ZIP includes recognition data and set icons. You don't need to install Python. Use your own screen mirroring software.

1. Extract the entire ZIP, keep the `runtime` folder in place, and open `MHO_Helper.exe`.
2. Switch to the game or mirror window. Press **F9** to start reading that window. Press **F9** again to stop.

Keep the window in front and unobstructed. The Player build processes frames locally without saving or uploading them. If F9 is unavailable, select the window in MHO Helper and click **開始標記** (**Start overlay** in the Beta 5 English interface).

## Read your Visage stats

On **Superior** (gold) Visages at **Lv. 1** or **Lv. 10**, the outline and dot next to each of the two stats show its roll. The tool leaves uncertain readings unmarked.

**MHO Helper color key**　🟡 Highest　🟢 High　🟠 Medium　🔴 Low　🔵 Fixed value

![Four Visages in Traditional Chinese. On the third card, Tobi-Kadachi, +3.62% is the highest roll and +1.75% is the lowest.](docs/images/grades.png)

## Check drops on the map

In **Monster Intel** and **Area Ecology**, icons above a monster show the possible Visage sets. The number at the bottom right is the Visage's **Cost**.

![Monster Intel with set icons above the monsters and Cost 3 or Cost 4 below](docs/images/map.png)

## Check your friends' monsters

With the game in Traditional Chinese, open **Friends**. The **Ecological Intel** column shows set icons next to each monster.

![The Friends screen with set icons beside the monsters and player details hidden](docs/images/friends.png)

Icons and data come from [MHFG](https://www.mhfg.quest/visages/), [MHO Hub](https://mhohub.com/visages/), and in-game screenshots. Images and trademarks belong to their respective owners.

[Game terminology and sources](docs/TERMINOLOGY.md) · [Developer guide (Traditional Chinese)](docs/DEVELOPMENT.md)

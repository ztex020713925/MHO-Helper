# MHO Helper

**繁體中文** · [English](README.en.md) · [日本語](README.ja.md)

《魔物獵人：旅人》非官方 Windows 工具。按 **F9**，在遊戲畫面直接看繪影的數值檔位、可能掉落的套裝和佔用值。

> **手機玩家請先將遊戲投影到 Windows 10／11（64 位元）電腦。** 標記只會出現在電腦上。工具介面為繁體中文，Beta 4 僅支援辨識繁中遊戲畫面。
>
> **英文版繪影的限制**　較長的詞條（如 `Ultimate Charge Rate`）可能換行，讓百分比移位或被卡片邊緣裁掉。這類排版目前無法可靠辨識，暫不支援。

**[下載 Beta 4 玩家版 ZIP（Windows x64）](https://github.com/ztex020713925/MHO-Helper/releases/download/v0.1.0-beta.4/MHO-Helper-0.1.0-beta.4-Player-win-x64.zip)** · [版本說明與 SHA-256](https://github.com/ztex020713925/MHO-Helper/releases/tag/v0.1.0-beta.4)

<details>
<summary>還沒投影到電腦？查看投影工具</summary>

- **Android** 可用 [scrcpy](https://github.com/Genymobile/scrcpy)，透過 USB 或 Wi-Fi 投影。
- **iPhone／iPad** 可在電腦開啟 [AirServer](https://www.airserver.com/WindowsDesktop) 等 AirPlay 接收工具。兩台裝置連上同一個 Wi-Fi，再從控制中心選「[螢幕鏡像輸出](https://support.apple.com/zh-tw/102661)」。

</details>

## 一鍵開始

玩家版已內建辨識資料和套裝圖示，免裝 Python。投影軟體需自備。

1. 完整解壓縮玩家包，保留 `runtime` 資料夾，開啟 `MHO_Helper.exe`。
2. 切到遊戲或投影視窗，按 **F9** 辨識目前視窗，再按一次停止。

請保持遊戲畫面在前景且不被遮住。玩家版只在本機辨識，不儲存或上傳畫面。若 F9 沒反應，可在工具內選擇視窗，點「開始標記」。

## 繪影的數值怎麼看？

支援 Lv.1 和 Lv.10 的超凡（金色）繪影。工具用外框和右側圓點標出卡片下方兩行數值的檔位，無法確認時不標記。

**工具自訂色階**　🟡 頂檔　🟢 高檔　🟠 中檔　🔴 低檔　🔵 固定值

![四張繪影的數值標記，第三張飛雷龍的 +3.62% 是頂檔，+1.75% 是低檔](docs/images/grades.png)

## 地圖掉落

在「魔物情報」或「區域生態」中，魔物上方的圖示代表可能掉落的繪影套裝。右下角的 `Cost` 是這張繪影的佔用值。

![魔物情報中標出可掉落的套裝和 Cost 3、Cost 4](docs/images/map.png)

## 好友生態情報

在好友列表的「生態情報」欄，魔物旁邊會顯示套裝圖示。

![好友資料已遮蔽，生態情報欄保留魔物與套裝圖示](docs/images/friends.png)

圖示和資料來源包含 [MHFG](https://www.mhfg.quest/visages/)、[MHO Hub](https://mhohub.com/zh-tw/visages/) 與遊戲截圖。圖像與商標歸各權利人所有。

[遊戲用語對照與查證來源](docs/TERMINOLOGY.md) · [開發指南](docs/DEVELOPMENT.md)

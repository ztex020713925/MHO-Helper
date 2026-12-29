# MHO Helper

**繁體中文** · [English](README.en.md) · [日本語](README.ja.md)

《魔物獵人：旅人》非官方 Windows 工具。直接在遊戲畫面查看繪影的數值檔位、魔物可能掉落的套裝和佔用值。

> **下載前，請先把手機遊戲投影到電腦視窗。** 需使用 Windows 10 22H2 或 Windows 11（x64）。投影軟體需自備，標記只會出現在電腦上。

## [下載 Beta 5 玩家版 ZIP（Windows x64）](https://github.com/ztex020713925/MHO-Helper/releases/download/v0.1.0-beta.5/MHO-Helper-0.1.0-beta.5-Player-win-x64.zip)

玩家包已內建辨識資料和套裝圖示，免裝 Python，也不用下載原始碼。[版本說明與 SHA-256](https://github.com/ztex020713925/MHO-Helper/releases/tag/v0.1.0-beta.5)

1. 在下載的 ZIP 上按右鍵，選「**全部解壓縮**」。
2. 開啟解壓縮後的資料夾，雙擊 **`MHO_Helper.exe`**。請把 `runtime` 資料夾留在旁邊。
3. 切到投影視窗，按 **F9** 開始辨識目前視窗，再按一次停止。

第一次使用可打開地圖的「魔物情報」，看看魔物上方是否出現套裝圖示。保持投影視窗在最前方，別讓其他視窗遮住遊戲。

<details>
<summary>還沒投影到電腦？查看投影工具</summary>

- **Android** 可用 [scrcpy](https://github.com/Genymobile/scrcpy)，透過 USB 或 Wi-Fi 投影。
- **iPhone／iPad** 可在電腦開啟 [AirServer](https://www.airserver.com/WindowsDesktop) 等 AirPlay 接收工具。兩台裝置連上同一個 Wi-Fi，再從控制中心選「[螢幕鏡像輸出](https://support.apple.com/zh-tw/102661)」。

</details>

<details>
<summary>按了 F9 卻沒看到標記？</summary>

- 請只開一個 MHO Helper。若 F9 已被占用，請選取投影視窗，點「開始標記」。要停止時，從工作列還原工具並點「停止標記」。
- 只有下方列出的畫面會顯示標記。若四張繪影有漏標，請把遊戲畫面放大到至少 900 像素寬。
- 若出現缺少檔案的訊息，請重新解壓縮整個 ZIP，從解壓縮後的資料夾啟動。

</details>

工具介面可在右上角切換繁中、英文或日文。遊戲語言自動辨識，繪影和地圖的英日文支援仍在測試中，好友頁僅支援繁中。玩家版在本機辨識，不儲存或上傳畫面。

## 繪影的數值怎麼看？

支援 Lv.1 和 Lv.10 的超凡（金色）繪影。工具用外框和右側圓點標出卡片下方兩行數值的檔位，無法確認時不標記。

**英文版限制**　長詞條如 `Ultimate Charge Rate` 可能換行，讓數值移位或超出卡片。工具會略過這些數值，因此一張卡可能只標一行或完全不標。

**工具自訂色階**　🟡 頂檔　🟢 高檔　🟠 中檔　🔴 低檔　🔵 固定值

![四張繪影的數值標記，第三張飛雷龍的 +3.62% 是頂檔，+1.75% 是低檔](docs/images/grades.png)

## 地圖掉落

在「魔物情報」或「區域生態」中，魔物上方的圖示代表可能掉落的繪影套裝。右下角的 `Cost` 是這張繪影的佔用值。

![魔物情報中標出可掉落的套裝和 Cost 3、Cost 4](docs/images/map.png)

## 好友生態情報

遊戲設為繁體中文時，好友列表「生態情報」欄中的魔物旁邊會顯示套裝圖示。

![好友資料已遮蔽，生態情報欄保留魔物與套裝圖示](docs/images/friends.png)

圖示和資料來源包含 [MHFG](https://www.mhfg.quest/visages/)、[MHO Hub](https://mhohub.com/zh-tw/visages/) 與遊戲截圖。圖像與商標歸各權利人所有。

[遊戲用語對照與查證來源](docs/TERMINOLOGY.md) · [開發指南](docs/DEVELOPMENT.md)

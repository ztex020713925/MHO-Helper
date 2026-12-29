# MHO Helper

《魔物獵人：旅人》非官方小工具。按 **F9**，在電腦畫面上直接看繪影檔位、魔物掉落套裝和 Cost。

> **手機玩家請先將遊戲畫面投影到 Windows 電腦。** MHO Helper 在 Windows 10／11（64 位元）上執行，無法直接裝在手機上。投影工具需自備。

## 怎麼投影？

- **Android** 可用 [scrcpy](https://github.com/Genymobile/scrcpy)，透過 USB 或 Wi-Fi 投影。
- **iPhone／iPad** 可在電腦開啟 [AirServer](https://www.airserver.com/WindowsDesktop) 等 AirPlay 接收工具。兩台裝置連上同一個 Wi-Fi，再從控制中心選「[螢幕鏡像輸出](https://support.apple.com/zh-tw/102661)」。

已經能在 Windows 視窗看到遊戲畫面，就可以直接開始。

## 一鍵開始

請在 [Releases](https://github.com/ztex020713925/MHO-Helper/releases) 選擇檔名含 **Player** 的 ZIP。玩家版已內建辨識資料和套裝圖示，免裝 Python。`Source code` 是原始碼，不含辨識資料。

1. 完整解壓縮玩家包，保留 `runtime` 資料夾，開啟 `MHO_Helper.exe`。
2. 切到遊戲或投影視窗，按 **F9** 辨識目前視窗，再按一次停止。

請保持遊戲畫面在前景且不被遮住。玩家版只在本機辨識，不儲存或上傳畫面。若 F9 沒反應，可在工具內選擇視窗，點「開始標記」。

## 繪影詞條

Lv.1 和 Lv.10 金色繪影的主詞條，從外框和右側圓點就能看出檔位。

🟡 金黃・頂檔　🟢 綠・高檔　🟠 橘・中檔　🔴 紅・低檔　🔵 藍・固定值

![四張繪影卡片的主詞條以不同顏色標出檔位](docs/images/grades.png)

## 地圖掉落

魔物上方是可能掉落的套裝圖示，右下角是繪影的 Cost。

![魔物情報中標出可掉落的套裝和 Cost 3、Cost 4](docs/images/map.png)

## 好友生態情報

在好友列表中，查看魔物旁的套裝圖示。

![好友資料已遮蔽，生態情報欄保留魔物與套裝圖示](docs/images/friends.png)

圖示和資料來源包含 [MHFG](https://www.mhfg.quest/visages/)、[MHO Hub](https://mhohub.com/zh-tw/visages/) 與遊戲截圖。圖像與商標歸各權利人所有。

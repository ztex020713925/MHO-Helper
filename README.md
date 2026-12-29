# MHO Helper

Windows 上的非官方《魔物獵人：旅人》畫面輔助工具。選擇遊戲或手機投影視窗，即可截圖或在畫面上疊加辨識結果。

**開發版** · 此儲存庫提供原始碼，未附遊戲素材、辨識資料、私人試算表或測試截圖。只用原始碼即可建置截圖工具。即時辨識還需要下列本機資料。

## Windows x64 可攜版

私人測試包請完整解壓後執行 `MHO_Helper.exe`，不必安裝 Python。務必保留同層的 `runtime` 資料夾。13 個套裝圖示內嵌於主程式，4 份辨識資料置於 `runtime/_internal`。詳見 [玩家使用說明](PLAYER.txt)。

### 重建私人測試包

在 Windows x64 使用 Python 3.11 的獨立虛擬環境。以下指令假設上一層資料夾有 4 份 NPZ 與 sets 目錄。原始碼下載檔本身不含素材。發行前需確認圖像與資料的散布權限。

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install numpy==2.2.5 opencv-python-headless==4.12.0.88 pillow==13.0.0 pyinstaller==6.22.3
.\.venv\Scripts\python.exe -X utf8 package.py .. ..\private-builds
```

輸出為 ZIP 和 SHA-256 校驗檔。打包腳本只從指定位置取用素材，不會打包截圖或 Google 試算表設定。

## 操作

- **F8** 將目前視窗的原始畫面存到 screenshots 資料夾。
- **F9** 開關即時標記。保持遊戲視窗在前景，避免其他視窗遮擋。
- 金色繪影支援 Lv.1、Lv.10 主詞條。紅、黃、綠、紫分別表示低、中、高、頂檔，藍色表示固定值。
- 魔物情報和區域生態顯示套裝圖示及 Cost。好友列表的生態情報顯示套裝圖示。

## 建置

在有 .NET Framework 4.x 編譯器的 Windows 電腦上，從專案根目錄執行 PowerShell。

```powershell
.\build.ps1
.\MHO_Helper.exe
```

## 即時辨識

使用 Python 3.11，在終端機執行 `python -m pip install -r requirements.txt`。工具透過 PATH 啟動 python.exe。畫面在本機處理，使用即時標記時不會上傳截圖。

從你有權使用的本機資料備份還原以下檔案。

| 路徑 | 用途 |
| --- | --- |
| glyphs.npz | 繪影字形樣本 |
| map_header.npz、panel_headers.npz | 地圖與好友列表定位樣本 |
| daily.npz | 魔物特徵、套裝和 Cost |
| sets/ | 以套裝名稱命名的 PNG 圖示 |

如需重建 daily.npz，將環境變數 `MHO_SHEET_ID` 設為相容的公開 Google 試算表 ID，再執行 `python refresh_daily.py`。這項操作會讀取「每日刷怪」分頁以及 MHFG 上的魔物圖示。資料欄位依序為屬性、刷取順位、遊戲圖示、魔物、日服名稱、Cost、可出套裝。既有本機快取可離線使用。

## 測試與素材

`python test_analyze.py` 和 `python test_map.py` 需要上述資料以及測試程式指定的本機截圖。請勿提交含有玩家帳號、角色名稱或好友清單的畫面。

參考資料來自 [MHFG](https://www.mhfg.quest/visages/) 和 [MHO Hub](https://mhohub.com/zh-tw/visages/)。遊戲名稱、圖像與商標歸各自權利人所有。

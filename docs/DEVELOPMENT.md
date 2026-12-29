# MHO Helper 開發指南

原始碼不含辨識資料與圖示。以下步驟僅供自行建置，使用可攜版無需安裝 Python。

## 建置可攜版

在 Windows x64 使用 Python 3.11 的獨立虛擬環境。以下指令假設上一層資料夾有下方的 5 份 NPZ 與 sets 目錄。原始碼下載檔本身不含素材。發行前需確認圖像與資料的散布權限。

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install numpy==2.2.5 opencv-python-headless==4.12.0.88 pillow==13.0.0 pyinstaller==6.22.3
.\.venv\Scripts\python.exe -X utf8 package.py .. ..\private-builds
```

輸出為玩家版 ZIP 和 SHA-256 校驗檔。加入 `--developer` 會另建開發版，保留 F8 截圖和開啟截圖資料夾。兩版請分開解壓、分開執行，以免搶用 F9。打包腳本只從指定位置取用素材，不會打包截圖或 Google 試算表設定。

Beta 5 改用百分號定位數字，另以兩個導覽圖示核對地圖頁面。若只有舊版 `glyphs.npz`，或缺少 `glyphs.npz`、`map_icons.npz`，打包程式會從素材目錄的 `screenshots` 子目錄讀取建模所用的繁中截圖，在暫存目錄重建所需檔案。舊版資料保持不變。已有新版資料時不需要截圖即可打包。

## 建置開發版（F8 截圖）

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
| glyphs.npz | Beta 5 的等級、佔用值、數字和百分號樣本 |
| map_icons.npz | 魔物情報、區域生態的跨語言導覽圖示 |
| map_header.npz、panel_headers.npz | 地圖與好友列表定位樣本 |
| daily.npz | 魔物特徵、套裝和 Cost |
| sets/ | 以套裝名稱命名的 PNG 圖示 |

從原始碼執行時，可將建模用的繁中截圖放在專案的 `screenshots` 目錄，分別執行 `python analyze.py --build` 和 `python build_map_templates.py` 重建前兩份資料。這兩個指令會覆寫專案目錄下的同名 NPZ。僅切換工具介面語言不會改變辨識方式。

如需重建 daily.npz，將環境變數 `MHO_SHEET_ID` 設為相容的公開 Google 試算表 ID，再執行 `python refresh_daily.py`。這項操作會讀取「每日刷怪」分頁以及 MHFG 上的魔物圖示。資料欄位依序為屬性、刷取順位、遊戲圖示、魔物、日服名稱、Cost、可出套裝。既有本機快取可離線使用。

## 測試與素材

`python test_analyze.py` 和 `python test_map.py` 需要上述資料以及測試程式指定的本機截圖。請勿提交含有玩家帳號、角色名稱或好友清單的畫面。

參考資料來自 [MHFG](https://www.mhfg.quest/visages/) 和 [MHO Hub](https://mhohub.com/zh-tw/visages/)。遊戲名稱、圖像與商標歸各自權利人所有。

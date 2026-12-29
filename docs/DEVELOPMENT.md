# MHO Helper 開發指南

[玩家指南](../README.md) · **繁體中文** · [English](DEVELOPMENT.en.md) · [日本語](DEVELOPMENT.ja.md)

想直接玩遊戲？請從玩家指南下載 Player ZIP。以下步驟供修改程式、測試或自行打包的人使用。

## 先跑不需遊戲素材的測試

在專案根目錄開啟 PowerShell，使用 64 位元 Python 3.11。以下指令不需要手機、遊戲截圖或辨識資料。

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install numpy==2.2.5 opencv-python-headless==4.12.0.88
.\.venv\Scripts\python.exe -m unittest -v test_rules
```

看到 `OK` 就表示數值分級、模糊判斷和模擬卡片定位通過測試。Linux 或 macOS 請將 `.\.venv\Scripts\python.exe` 換成 `.venv/bin/python`。測試內容見 [test_rules.py](../test_rules.py)。

## 在 Windows 執行開發版

即時標記需要 Windows x64 和 .NET Framework 4.x 的 C# 編譯器。原始碼不含遊戲素材。可從解壓後的 Beta 5 玩家包 `runtime/_internal/` 複製下列 5 個 NPZ 到專案根目錄，和 `analyze.py` 放在一起。

| 本機檔案 | 用途 |
| --- | --- |
| `glyphs.npz` | 等級、佔用值、數字和百分號 |
| `map_icons.npz` | 跨語言地圖導覽圖示 |
| `map_header.npz`、`panel_headers.npz` | 地圖和好友頁定位 |
| `daily.npz` | 魔物特徵、套裝和佔用值 |

套裝圖示內嵌在玩家版 EXE。開發版要顯示這些圖示，請另備有權使用的 13 個 PNG，放在 `sets/`，檔名見 [package.py](../package.py)。接續上面的環境執行以下指令。

```powershell
.\.venv\Scripts\python.exe -m pip install pillow==13.0.0
$env:Path = "$PWD\.venv\Scripts;$env:Path"
.\build.ps1
.\MHO_Helper.exe
```

開發版先選擇遊戲或投影視窗。**F9** 開始或停止標記，**F8** 會將畫面存到 `screenshots/`。同時只開一版，避免搶用 F9。請勿提交玩家帳號、角色名稱、好友清單或私人設定。

## 測試截圖與更新資料

- 用 `python analyze.py --check-image screenshot.png` 測試自己的圖片。輸出為 JSON，`[]` 表示沒有可標記的項目。
- `python test_analyze.py` 與 `python test_map.py` 需要各自指定的原始測試截圖，放在 `screenshots/`。這些原圖未隨專案或玩家包提供。
- 只有需要重建模板時，才執行 `python analyze.py --build` 或 `python build_map_templates.py`。兩者需要程式指定的原始截圖，分別會覆寫 `glyphs.npz` 和 `map_icons.npz`。
- 既有 `daily.npz` 可離線使用。如需更新，先執行 `python -m pip install requests openpyxl`，在本機設定環境變數 `MHO_SHEET_ID` 後執行 `python refresh_daily.py`。此步驟會連線讀取相容的公開 Google 試算表「每日刷怪」分頁及 [MHFG](https://www.mhfg.quest/visages/) 圖示。欄位順序為屬性、刷取順位、遊戲圖示、魔物、日服名稱、Cost、可出套裝。

## 打包 Windows 玩家版

確認 5 個 NPZ 和 13 個圖示都已備妥。以下指令從專案根目錄讀取素材，將 ZIP 和 SHA-256 校驗檔寫到專案外的 `..\private-builds`。

```powershell
.\.venv\Scripts\python.exe -m pip install pyinstaller==6.22.3
.\.venv\Scripts\python.exe -X utf8 package.py . ..\private-builds
```

加上 `--developer` 可打包含 F8 截圖功能的開發版。打包程式不會收錄原始截圖或試算表設定。使用舊版字形檔或缺少字形、地圖圖示檔時，打包程式會嘗試以指定的原始截圖在暫存目錄重建，不會改寫原有資料。

參考資料來自 [MHFG](https://www.mhfg.quest/visages/) 和 [MHO Hub](https://mhohub.com/zh-tw/visages/)。遊戲名稱、圖像與商標歸各自權利人所有。對外發行前請確認圖像與資料的散布權限。

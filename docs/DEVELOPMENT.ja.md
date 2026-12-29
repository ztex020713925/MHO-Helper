# MHO Helper 開発ガイド

[プレイヤー向けガイド](../README.ja.md) · [繁體中文](DEVELOPMENT.md) · [English](DEVELOPMENT.en.md) · **日本語**

ゲームで使う方はプレイヤー向けガイドから Player ZIP をダウンロードしてください。このページでは、テスト、開発、配布用 ZIP の作成方法を説明します。

## ゲームの画像を使わずにテストする

64 ビット版 Python 3.11 を用意し、リポジトリのルートで PowerShell を開きます。スマートフォン、スクリーンショット、認識用データは不要です。

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install numpy==2.2.5 opencv-python-headless==4.12.0.88
.\.venv\Scripts\python.exe -m unittest -v test_rules
```

`OK` が表示されれば成功です。[test_rules.py](../test_rules.py) では、数値の評価、判別が難しい場合の処理、合成画像によるカードの検出をテストします。Linux や macOS では `.\.venv\Scripts\python.exe` を `.venv/bin/python` に置き換えてください。

## Windows で開発版を起動する

リアルタイム表示には Windows x64 と .NET Framework 4.x の C# コンパイラが必要です。リポジトリにはゲームの素材が含まれていません。Beta 5 の Player ZIP を展開し、`runtime/_internal/` にある以下の 5 ファイルをリポジトリのルート（`analyze.py` と同じ場所）にコピーしてください。

| ファイル | 用途 |
| --- | --- |
| `glyphs.npz` | レベル、コスト、数字、パーセント記号の認識 |
| `map_icons.npz` | 各言語に共通するマップの操作アイコン |
| `map_header.npz`、`panel_headers.npz` | マップとフレンド画面の判別 |
| `daily.npz` | モンスターの特徴量、絵装セット、コスト |

プレイヤー版ではセットアイコンが EXE に埋め込まれています。開発版でも表示するには、使用許可のある PNG 画像 13 枚を別途 `sets/` に用意してください。ファイル名は [package.py](../package.py) を参照してください。先ほどの PowerShell で次のコマンドを実行します。

```powershell
.\.venv\Scripts\python.exe -m pip install pillow==13.0.0
$env:Path = "$PWD\.venv\Scripts;$env:Path"
.\build.ps1
.\MHO_Helper.exe
```

開発版でゲームまたはミラーリングのウィンドウを選びます。**F9** で表示を開始・停止し、**F8** で画面を `screenshots/` に保存できます。F9 の競合を避けるため、プレイヤー版と開発版は同時に起動しないでください。プレイヤー ID、キャラクター名、フレンドリスト、個人設定はコミットしないでください。

## スクリーンショットのテストとデータの更新

- 手元の画像で試すには `python analyze.py --check-image screenshot.png` を実行してください。結果は JSON 形式です。`[]` の場合はマークが付きません。
- `python test_analyze.py` と `python test_map.py` の実行には、各テストが指定する元の画像を `screenshots/` に置く必要があります。これらの画像はリポジトリやプレイヤー版には含まれません。
- テンプレートを再作成する場合、`python analyze.py --build` は `glyphs.npz` を、`python build_map_templates.py` は `map_icons.npz` を上書きします。それぞれのスクリプトで指定された元の画像が必要です。
- 同梱の `daily.npz` はオフラインで使えます。更新するには `python -m pip install requests openpyxl` を実行し、ローカルの環境変数 `MHO_SHEET_ID` を設定して `python refresh_daily.py` を実行します。公開 Google スプレッドシートの「每日刷怪」タブと [MHFG](https://www.mhfg.quest/visages/) のアイコンを取得します。列の順序は属性、順位、ゲームアイコン、モンスター、日本語名、コスト、入手可能なセットです。

## Windows 向けの配布用 ZIP を作成する

NPZ ファイル 5 個とアイコン 13 枚を用意し、リポジトリのルートで次のコマンドを実行します。ZIP と SHA-256 チェックサムはリポジトリ外の `..\private-builds` に保存されます。

```powershell
.\.venv\Scripts\python.exe -m pip install pyinstaller==6.22.3
.\.venv\Scripts\python.exe -X utf8 package.py . ..\private-builds
```

末尾に `--developer` を付けると F8 で撮影できる開発版になります。元の画像やスプレッドシートの設定は ZIP に含まれません。旧版の文字データを使う場合や、文字またはマップアイコンのデータがない場合は、指定の元画像から一時フォルダー内に再作成します。既存のデータは上書きしません。

データの出典は [MHFG](https://www.mhfg.quest/visages/) と [MHO Hub](https://mhohub.com/ja/visages/) などです。ゲーム名、画像、商標は各権利者に帰属します。配布前に画像とデータの再配布条件を確認してください。

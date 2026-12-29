# MHO Helper developer guide

[Player guide](../README.en.md) · [繁體中文](DEVELOPMENT.md) · **English** · [日本語](DEVELOPMENT.ja.md)

Just want to play? Download the Player ZIP from the player guide. These instructions are for testing, changing or packaging the app.

## Run the tests without game assets

Open PowerShell in the repository root with 64-bit Python 3.11 installed. You can run these tests without a phone, screenshots or recognition data.

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install numpy==2.2.5 opencv-python-headless==4.12.0.88
.\.venv\Scripts\python.exe -m unittest -v test_rules
```

Look for `OK`. [test_rules.py](../test_rules.py) checks roll grades, ambiguous readings and card detection on a synthetic image. On Linux or macOS, replace `.\.venv\Scripts\python.exe` with `.venv/bin/python`.

## Run the developer build on Windows

The live overlay needs Windows x64 and the .NET Framework 4.x C# compiler. The source tree omits game assets. Copy these five NPZ files from `runtime/_internal/` in the extracted Beta 5 Player ZIP into the repository root next to `analyze.py`.

| Local file | Purpose |
| --- | --- |
| `glyphs.npz` | Level, Cost, digits and percent signs |
| `map_icons.npz` | Map navigation icons shared across languages |
| `map_header.npz`, `panel_headers.npz` | Map and Friends screen detection |
| `daily.npz` | Monster features, sets and Cost |

The Player EXE embeds the set icons. To show them in a source build, provide your own authorized copies of the 13 PNG files in `sets/`. See [package.py](../package.py) for their names. Continue in the same shell.

```powershell
.\.venv\Scripts\python.exe -m pip install pillow==13.0.0
$env:Path = "$PWD\.venv\Scripts;$env:Path"
.\build.ps1
.\MHO_Helper.exe
```

Select the game or mirror window in the developer build. **F9** toggles the overlay. **F8** saves a frame to `screenshots/`. Run only one edition at a time to avoid F9 conflicts. Keep player IDs, character names, friends lists and private settings out of commits.

## Check screenshots and update data

- Run `python analyze.py --check-image screenshot.png` on your own image. The output is JSON. An empty list `[]` means there are no marks.
- `python test_analyze.py` and `python test_map.py` need the specific screenshots named in those tests under `screenshots/`. These original images are excluded from the repository and the player package.
- To rebuild the templates, `python analyze.py --build` overwrites `glyphs.npz` and `python build_map_templates.py` overwrites `map_icons.npz`. Both require the original captures specified in the scripts.
- The bundled `daily.npz` works offline. To refresh it, run `python -m pip install requests openpyxl`, set the local environment variable `MHO_SHEET_ID` and run `python refresh_daily.py`. This contacts a compatible public Google Sheet (tab `每日刷怪`) and downloads icons from [MHFG](https://www.mhfg.quest/visages/). Columns in order are attribute, rank, game icon, monster, Japanese name, Cost and available sets.

## Package the Windows player build

With all five NPZ files and 13 icons in place, run the following from the repository root. The ZIP and SHA-256 checksum go to `..\private-builds` outside the repository.

```powershell
.\.venv\Scripts\python.exe -m pip install pyinstaller==6.22.3
.\.venv\Scripts\python.exe -X utf8 package.py . ..\private-builds
```

Append `--developer` to include F8 screenshot capture. Packaging excludes raw screenshots and spreadsheet settings. If the glyphs are outdated or the glyph or map icon files are missing, the packager tries to rebuild them in a temporary directory from the specified original captures. It leaves existing data intact.

Data sources include [MHFG](https://www.mhfg.quest/visages/) and [MHO Hub](https://mhohub.com/visages/). Game names, images and trademarks belong to their respective owners. Check redistribution rights for images and data before publishing a build.

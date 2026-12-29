"""Create a private portable bundle from an explicit allowlist of local assets."""
from pathlib import Path
import shutil, subprocess, sys, tempfile, os, hashlib, zipfile
from PIL import Image
import numpy as np

ROOT = Path(__file__).resolve().parent
assets = Path(sys.argv[1]).resolve()
dest = Path(sys.argv[2]).resolve()
dest.mkdir(parents=True, exist_ok=True)
developer = "--developer" in sys.argv[3:]
edition = "Developer" if developer else "Player"
name = f"MHO-Helper-0.1.0-beta.4-{edition}-win-x64"
icons = "猛力 灼焰 水御 湧雷 武技 引導 恩賜 守護 破龍 共鳴 冰霜 風暴之主宰 不屈毀滅者".split()
data = ["glyphs.npz", "daily.npz", "map_header.npz", "panel_headers.npz"]
if sys.maxsize <= 2**32:
    raise SystemExit("Use 64-bit Python")
with np.load(assets/"daily.npz") as daily:
    missing = {k for row in daily["sets"] for k in row.split("+") if k} - set(icons)
    if missing:
        raise ValueError(missing)

with tempfile.TemporaryDirectory(dir=dest) as tmp:
    build = Path(tmp)
    package = build/name
    package.mkdir()
    resources = []
    for icon in icons:
        path = assets/"sets"/(icon+".png")
        with Image.open(path) as im:
            im.verify()
        resources.append(f"/resource:{path},sets.{path.name}")
    csc = Path(os.environ["WINDIR"])/"Microsoft.NET/Framework64/v4.0.30319/csc.exe"
    subprocess.run([csc, "/nologo", "/codepage:65001", "/target:winexe", "/platform:x64",
                    *(["/define:DEVELOPER"] if developer else []),
                    f"/out:{package/'MHO_Helper.exe'}", *resources, "Capture.cs", "Overlay.cs"],
                   cwd=ROOT, check=True)
    subprocess.run([sys.executable, "-m", "PyInstaller", "--onedir", "--console", "--noupx",
                    "--name", "MHO_Reader", "--log-level", "WARN",
                    *[f"--add-data={assets/file};." for file in data], ROOT/"analyze.py"],
                   cwd=build, check=True)
    runtime = package/"runtime"
    shutil.move(build/"dist/MHO_Reader", runtime)
    for file in data:
        if (runtime/"_internal"/file).read_bytes() != (assets/file).read_bytes():
            raise ValueError(file)
    licenses = package/"licenses"
    licenses.mkdir()
    shutil.copy(Path(sys.base_prefix)/"LICENSE.txt", licenses/"Python.txt")
    site = Path(np.__file__).parent.parent
    for pattern in ("numpy-*.dist-info/**/LICENSE*", "pillow-*.dist-info/**/LICENSE*",
                    "cv2/LICENSE*.txt","PyInstaller-*.dist-info/**/COPYING*","pyinstaller-*.dist-info/**/COPYING*"):
        for file in site.glob(pattern):
            if file.is_file():
                shutil.copy(file, licenses/(file.relative_to(site).parts[0].split("-")[0]+"-"+file.name))
    guide = (ROOT/"PLAYER.txt").read_text(encoding="utf-8-sig")
    if developer:
        guide = guide.replace("玩家版", "開發版")
        player_step = "2. 切到遊戲或投影視窗，按 F9 辨識目前視窗，再按一次停止。"
        if player_step not in guide:
            raise ValueError("Update the developer shortcut guide to match PLAYER.txt")
        guide = guide.replace(player_step,
            "2. 在工具內選擇遊戲或投影視窗，按 F9 開始標記，再按一次停止。\n"
            "3. 按 F8 或「截取」將畫面存到 screenshots，按「開啟截圖資料夾」查看。")
    (package/"使用說明.txt").write_text(guide, encoding="utf-8-sig")
    subprocess.run([runtime/"MHO_Reader.exe"],input=b"0 1 1\n",check=True,timeout=30,stdout=subprocess.PIPE)
    archive = dest/(name+".zip")
    with zipfile.ZipFile(build/archive.name,"w",zipfile.ZIP_DEFLATED,compresslevel=6) as z:
        for file in sorted(package.rglob("*")):
            if file.is_file():
                z.write(file,file.relative_to(build))
    (build/archive.name).replace(archive)
    digest = hashlib.sha256(archive.read_bytes()).hexdigest()
    archive.with_suffix(".sha256").write_text(f"{digest}  {archive.name}\n", encoding="ascii")
    print(archive, digest)

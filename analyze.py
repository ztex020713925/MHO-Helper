"""Local OCR for gold reward cards. All percentages stored in hundredths."""
import ctypes
from functools import cache
from ctypes import wintypes
from pathlib import Path
import sys
import cv2 as cv
import numpy as np

cv.setNumThreads(2)
ROOT = Path(__file__).resolve().parent
DATA = ROOT / "glyphs.npz"
LEVEL1 = {
    (1,"element"): (156,207,249,311), (1,"crit"): (92,123,147,184),
    (1,"energy"): (91,121,145,181), (3,"element"): (244,326,391,488),
    (3,"energy"): (167,223,267,334), (4,"crit"): (175,234,280,351),
    (4,"energy"): (181,241,289,362),
}
LEVEL10 = {
    (1,"element"): (309,414,501,626), (1,"crit"): (182,249,291,364),
    (1,"energy"): (181,238,289,361), (3,"element"): (487,650,778,974),
    (3,"energy"): (338,448,537,667), (4,"crit"): (346,468,559,702),
    (4,"energy"): (361,484,577,722),
}
TABLES = {1: LEVEL1, 10: LEVEL10}
FIXED = {1: {"energy":292,"element":427}, 10: {"energy":580,"element":850}}

def classify(level,cost,key,value):
    if cost==3 and FIXED.get(level,{}).get(key)==value:
        return 4
    options=TABLES.get(level,{}).get((cost,key),())
    return options.index(value) if value in options else -1

# Known first-digit positions in the four Traditional Chinese training images.
TRAIN_X = {"energy":183, "element":165, "crit":156}
ROWS = (345,371)
DIGIT_OFFSETS = (0,15,26)
PERCENT_OFFSET = 31

def grade_for_roll(level,cost,value):
    # No translated label is required. Fail closed if future data adds a
    # second stat with the same percentage for this level and Cost.
    keys = {key for c,key in TABLES.get(level,{}) if c==cost}
    if cost==3:
        keys.update(FIXED.get(level,{}))
    grades = [classify(level,cost,key,value) for key in keys]
    matches = [grade for grade in grades if grade>=0]
    return matches[0] if len(matches)==1 else -1

def cards(frame,overview=False):
    mask = cv.inRange(cv.cvtColor(frame,cv.COLOR_BGR2HSV),(12,60,195),(40,255,255))
    contours = cv.findContours(mask,cv.RETR_EXTERNAL,cv.CHAIN_APPROX_SIMPLE)[0]
    bounds = [(x,y,w,h) for x,y,w,h in map(cv.boundingRect,contours)
              if w >= 120 and 1.34 < h/w < 1.47]
    # On the character overview, gold lighting can merge the main card
    # with the background. Check its slot, but still require the usual
    # gold fill, badges, percentage signs and unambiguous rolls.
    if overview:
        from monsters import viewport
        view=viewport(frame)
        if view:
            dx,dy,s=view
            x,y=dx+round(467*s),dy+round(263*s)
            w,h=round(417*s),round(584*s)
            gold=mask[y:y+h,x:x+w]
            # Never replace a detected reward card overlapping this slot.
            occupied=any(abs(b[0]-x)<w*.5 and abs(b[1]-y)<h*.5 for b in bounds)
            if not occupied and cv.countNonZero(gold)>.40*gold.size:
                bounds.append((x,y,w,h))
    for x,y,w,h in sorted(bounds):
        gray = cv.cvtColor(frame[y:y+h,x:x+w],cv.COLOR_BGR2GRAY)
        yield (x,y,w,h), cv.resize(gray,(288,404),interpolation=cv.INTER_CUBIC)

def ink(a):
    return np.clip((200-a.astype(np.float32))*1.7,0,255).astype(np.uint8)

def build(screenshots=ROOT/"screenshots", output=DATA):
    # Label individual character samples once. Runtime has no dependency on screenshots.
    data={}
    for level,file,labels in [
        (1,"20261229_163150_841",[(3,"element326","energy223"),(1,"crit123","energy121"),(4,"energy181","energy181"),(3,"energy292","energy292")]),
        (1,"20261229_163248_181",[(3,"energy167","energy267"),(1,"crit092","energy121"),(4,"energy362","crit175"),(1,"crit147","element207")]),
        (10,"20261229_182720_853",[(1,"element414","element414")]),
        (10,"20261229_182726_148",[(4,"crit702","energy361")])]:
        path=screenshots/(file+".png")
        frame=cv.imdecode(np.fromfile(path,dtype=np.uint8),cv.IMREAD_COLOR)
        if frame is None:
            raise ValueError(f"Cannot read Visage reference: {path}")
        for (_,a),(cost,*lines) in zip(cards(frame),labels,strict=True):
            data.setdefault("cost"+str(cost),[]).append(a[62:84,11:28])
            # Keep only the digits. The preceding Lv. / LV differs by locale.
            left = 263 if level==1 else 246
            data.setdefault("lv"+str(level),[]).append(a[15:39,left:278])
            for row,line in zip(ROWS,lines):
                x=TRAIN_X[line[:-3]]
                b=ink(a[row-9:row+10])
                start=x+PERCENT_OFFSET
                data.setdefault("percent",[]).append(b[:,start:start+15])
                for digit,dx in zip(line[-3:],DIGIT_OFFSETS):
                    data.setdefault(digit,[]).append(b[:,x+dx-5:x+dx+5])
    np.savez_compressed(output,**data)

@cache
def templates():
    with np.load(DATA) as archive:
        if "percent" not in archive:
            raise ValueError("Beta 5 needs updated glyphs.npz. Run python analyze.py --build.")
        return dict(archive)

def match(area,samples):
    return max(cv.minMaxLoc(cv.matchTemplate(area,s,cv.TM_CCOEFF_NORMED))[1] for s in samples)

def best_match(scores,minimum,margin):
    first,second,*_=sorted(scores,reverse=True)
    if first[0]>=minimum and first[0]-second[0]>=margin:
        return first[1]

def read(a,debug=False):
    t=templates()
    cost=best_match(((match(a[56:90,6:33],t["cost"+str(k)]),k) for k in (1,3,4)),.68,.08)
    # Only search the right end of the badge. The 1 in 10 must not match Lv.1.
    level=best_match(((match(a[8:46,left:286],t["lv"+str(k)]),k)
                      for k,left in [(1,258),(10,238)]),.75,.08)
    if cost is None or level is None: return
    for row in ROWS:
        band=ink(a[row-16:row+17])
        # Search in the right half of the row. A percentage centred on a
        # separate line (English text overflow) is intentionally out of range.
        score,(px,py)=max(cv.minMaxLoc(cv.matchTemplate(
            band[:,178:268],sample,cv.TM_CCOEFF_NORMED))[1::2] for sample in t["percent"])
        if score<.71: continue
        x=178+px-PERCENT_OFFSET
        value=0
        for dx in DIGIT_OFFSETS:
            patch=band[:,x+dx-8:x+dx+8]
            digit=best_match(((match(patch,t[str(i)]),i) for i in range(10)),.68,.025)
            if digit is None: break
            value=value*10+digit
        else:
            grade=grade_for_roll(level,cost,value)
            if debug: print(level,cost,value,grade,round(score,2))
            if grade>=0:
                # Rows are centred. Mirror the end of the % sign about x=144
                # to fit both short and long labels without clipping the text.
                yield row+py-7,2*(x+51-144),grade

def analyze(frame,debug=False):
    import monsters
    panel=monsters.recognize(frame)
    if panel is not None: return panel
    boxes=[]
    for (x,y,w,h),a in cards(frame,overview=True):
        for row,width,grade in read(a,debug):
            boxes.append((round(x+w*(288-width)/576),round(y+h*(row-11.5)/404),
                          round(w*width/288),round(h*23/404),grade))
    return boxes

def serve():
    from PIL import ImageGrab
    user=ctypes.windll.user32
    user.SetProcessDpiAwarenessContext(ctypes.c_void_p(-4))
    user.GetForegroundWindow.restype=wintypes.HWND
    for line in sys.stdin:
        result=[]
        try:
            handle,w,h=map(int,line.split())
            p=wintypes.POINT()
            if user.GetForegroundWindow()==handle and user.ClientToScreen(wintypes.HWND(handle),ctypes.byref(p)):
                image=ImageGrab.grab((p.x,p.y,p.x+w,p.y+h),all_screens=True)
                if user.GetForegroundWindow()==handle:
                    result=analyze(cv.cvtColor(np.asarray(image),cv.COLOR_RGB2BGR))
        except (OSError,ValueError,cv.error) as exc:
            print(exc,file=sys.stderr)
        print(";".join(",".join(map(str,b)) for b in result),flush=True)

if __name__=="__main__":
    if sys.argv[1:]==["--build"]:
        build()
        sys.exit()
    sys.stdout.reconfigure(encoding="utf-8")
    if sys.argv[1:2] == ["--check-image"]:
        import json
        for path in sys.argv[2:]:
            frame = cv.imdecode(np.fromfile(path, dtype=np.uint8), cv.IMREAD_COLOR)
            print(json.dumps(analyze(frame), default=str))
    else:
        serve()



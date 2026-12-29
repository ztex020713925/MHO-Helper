"""Local OCR for gold reward cards. All percentages stored in hundredths."""
import monsters
import ctypes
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

# First digit centre and label width in a normalized 288 x 404 crop
LAYOUT = {"energy":(183,188), "element":(165,152), "crit":(156,134)}
ROWS = (345,371)

def cards(frame):
    mask = cv.inRange(cv.cvtColor(frame,cv.COLOR_BGR2HSV),(12,60,195),(40,255,255))
    contours = cv.findContours(mask,cv.RETR_EXTERNAL,cv.CHAIN_APPROX_SIMPLE)[0]
    for x,y,w,h in sorted(cv.boundingRect(c) for c in contours):
        if w >= 120 and 1.34 < h/w < 1.47:
            gray = cv.cvtColor(frame[y:y+h,x:x+w],cv.COLOR_BGR2GRAY)
            yield (x,y,w,h), cv.resize(gray,(288,404),interpolation=cv.INTER_CUBIC)

def ink(a):
    return np.clip((200-a.astype(np.float32))*1.7,0,255).astype(np.uint8)

def build():
    # Label individual character samples once. Runtime has no dependency on screenshots.
    data={}
    for level,file,labels in [
        (1,"20261229_163150_841",[(3,"element326","energy223"),(1,"crit123","energy121"),(4,"energy181","energy181"),(3,"energy292","energy292")]),
        (1,"20261229_163248_181",[(3,"energy167","energy267"),(1,"crit092","energy121"),(4,"energy362","crit175"),(1,"crit147","element207")]),
        (10,"20261229_182720_853",[(1,"element414","element414")]),
        (10,"20261229_182726_148",[(4,"crit702","energy361")])]:
        frame=cv.imread(str(ROOT/"screenshots"/(file+".png")))
        for (_,a),(cost,*lines) in zip(cards(frame),labels,strict=True):
            data.setdefault("cost"+str(cost),[]).append(a[62:84,11:28])
            # Match the whole level badge including the final digit.
            left = 228 if level==1 else 212
            data.setdefault("lv"+str(level),[]).append(a[15:39,left:278])
            for row,line in zip(ROWS,lines):
                key=line[:-3]
                x=LAYOUT[key][0]
                b=ink(a[row-9:row+10])
                data.setdefault(key,[]).append(b[:,288-x-11:x-6])
                for digit,dx in zip(line[-3:],(0,15,26)):
                    data.setdefault(digit,[]).append(b[:,x+dx-5:x+dx+5])
    np.savez_compressed(DATA,**data)

def match(area,samples):
    return max(cv.minMaxLoc(cv.matchTemplate(area,s,cv.TM_CCOEFF_NORMED))[1] for s in samples)

def read(a,debug=False):
    costs=[(match(a[56:90,6:33],T["cost"+str(k)]),k) for k in (1,3,4)]
    confidence,cost=max(costs)
    lv,level=max((match(a[9:45,(222 if n==1 else 206):284],T["lv"+str(n)]),n) for n in TABLES)
    if debug: print(level,cost,round(confidence,2),round(lv,2))
    if confidence<.68 or lv<.75: return
    for row in ROWS:
        b=ink(a[row-13:row+14])
        score,key=max((match(b[:,288-x-16:x-1],T[k]),k) for k,(x,_) in LAYOUT.items())
        if score<.62: continue
        x,width=LAYOUT[key]
        results=[]
        for dx in (0,15,26):
            patch=b[:,x+dx-7:x+dx+7]
            results.append(sorted([(match(patch,T[str(i)]),i) for i in range(10)],reverse=True))
        value=sum(r[0][1]*m for r,m in zip(results,(100,10,1)))
        if debug: print(key,value,round(score,2),[(round(r[0][0],2),round(r[0][0]-r[1][0],2),r[1][1]) for r in results])
        grade=classify(level,cost,key,value)
        if any(r[0][0]<.68 or r[0][0]-r[1][0]<.025 for r in results): grade=-1
        yield row,width,grade

def analyze(frame,debug=False):
    panel=monsters.recognize(frame)
    if panel is not None: return panel
    boxes=[]
    for (x,y,w,h),a in cards(frame):
        for row,width,grade in read(a,debug):
            boxes.append((round(x+w*(288-width)/576),round(y+h*(row-11.5)/404),
                          round(w*width/288),round(h*23/404),grade))
    return boxes

if __name__=="__main__" and "--build" in sys.argv: build()
with np.load(DATA) as archive: T=dict(archive)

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

if __name__=="__main__" and "--build" not in sys.argv:
    sys.stdout.reconfigure(encoding="utf-8")
    if sys.argv[1:2] == ["--check-image"]:
        import json
        for path in sys.argv[2:]:
            frame = cv.imdecode(np.fromfile(path, dtype=np.uint8), cv.IMREAD_COLOR)
            print(json.dumps(analyze(frame), default=str))
    else:
        serve()



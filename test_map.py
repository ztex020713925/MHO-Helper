from analyze import analyze, ROOT, cv
from monsters import SETS, NAMES, locate

def test_map():
    # Column-major, top to bottom. Check actual set drops.
    fixtures=[
        ("202150_853", "灼焰+引導 灼焰+猛力 灼焰 湧雷+恩賜 灼焰 灼焰+引導 恩賜+守護 引導 猛力 武技+引導 湧雷+恩賜 猛力+恩賜 灼焰+引導 湧雷+恩賜"),
        ("202156_387", "灼焰+猛力 猛力 灼焰 灼焰+引導 湧雷+恩賜 恩賜+守護 灼焰+引導 武技+引導 湧雷+恩賜 引導 灼焰 水御+守護 破龍+共鳴 灼焰+引導"),
        ("202200_054", "水御 冰霜+風暴之主宰 灼焰 武技 猛力+武技 引導 破龍+共鳴 引導 風暴之主宰 猛力+武技 猛力+恩賜 灼焰"),
    ]
    fixtures.append(("223738_948",fixtures[0][1]))
    costs={"202150_853":"43443434334343","202156_387":"33344343344344",
           "202200_054":"333343443433","223738_948":"43443434334343"}
    for suffix,expected in fixtures:
        frame=cv.imread(str(ROOT/"screenshots"/("20261229_"+suffix+".png")))
        for w in (frame.shape[1],900,960,1120,1280,1440,1667,1920,2001,2102,2454,2560):
            a=cv.resize(frame,(w,round(w*1110/2454)),interpolation=cv.INTER_AREA)
            for pad in ((0,0),(30,0),(0,70)):
                b=cv.copyMakeBorder(a,pad[0],pad[0],pad[1],pad[1],cv.BORDER_CONSTANT)
                boxes=sorted(analyze(b),key=lambda r:(r[0],r[1]))
                assert [r[4] for r in boxes]==expected.split(),(suffix,w,pad,boxes)
                assert "".join(str(r[6]) for r in boxes)==costs[suffix],(suffix,w,boxes)
                for x,y,tw,th,sets,side,cost in boxes:
                    assert side=="top" and cost in (3,4)
                    assert sets and len(sets.split("+"))<=2
                    assert x>=pad[1] and y>=pad[0] and x+tw<=w+pad[1]
    assert SETS[list(NAMES).index("融光種風漂龍")]=="冰霜+風暴之主宰"

def test_localized_maps():
    # Matching areas in the English and Japanese captures should yield identical
    # drops, including both adjacent gold tiles. Expected order is column-major.
    fixtures=[
        (("021944_012","022104_246","024205_258"), "region",
         "灼焰+引導 灼焰+猛力 灼焰 湧雷+恩賜 灼焰+引導 恩賜+守護 引導 猛力 湧雷+恩賜 猛力+恩賜 灼焰+引導", "43444343434"),
        (("021950_134","022119_675","024215_400"), "intel",
         "灼焰+引導 灼焰+猛力 灼焰 湧雷+恩賜 灼焰 灼焰+引導 恩賜+守護 引導 猛力 武技+引導 湧雷+恩賜 猛力+恩賜 灼焰+引導 湧雷+恩賜", "43443434334343"),
        (("021954_328",), "intel",
         "猛力 灼焰 灼焰+引導 湧雷+恩賜 灼焰+引導 武技+引導 湧雷+恩賜 引導 水御+守護 破龍+共鳴 灼焰+引導", "33444334344"),
        (("022003_882",), "region",
         "灼焰+引導 湧雷+恩賜 湧雷+恩賜 猛力+武技 湧雷+恩賜 引導 冰霜+共鳴 冰霜 灼焰+引導 武技", "4434343344"),
        (("022115_030",), "region",
         "灼焰 武技 猛力+武技 引導 風暴之主宰 猛力+恩賜 灼焰", "3344333"),
        (("022124_778",), "intel",
         "水御 冰霜+風暴之主宰 灼焰 武技 引導 破龍+共鳴 引導 猛力+武技 猛力+恩賜", "333334443"),
        (("024238_666","025024_949"), "intel", # Priority targets with and without the pointer.
         "灼焰+引導 水御+守護 灼焰+引導 灼焰+引導 湧雷+恩賜", "44443"),
    ]
    for suffixes,mode,expected,costs in fixtures:
        for suffix in suffixes:
            frame=cv.imread(str(ROOT/"screenshots"/("20261230_"+suffix+".png")))
            h,w=frame.shape[:2]
            scale=w/2454
            # Hide the Chinese titles on the new scrcpy fixtures. Only the
            # navigation icons should identify the page in these tests.
            if suffix in ("024205_258","024215_400","024238_666","025024_949"):
                frame[:round(115*scale),:round(480*scale)]=96
                frame[round(200*scale):round(265*scale),round(320*scale):round(545*scale)]=96
            for width in (w,900,960,1280,1440,1920):
                a=cv.resize(frame,(width,round(h*width/w)),interpolation=cv.INTER_AREA)
                for dx,dy in ((0,0),(35,17)):
                    b=cv.copyMakeBorder(a,dy,dy,dx,dx,cv.BORDER_CONSTANT)
                    origin=locate(b)
                    assert origin and origin[-1]==mode,(suffix,width,dx,dy,origin)
                    boxes=sorted(analyze(b),key=lambda r:(r[0],r[1]))
                    assert [r[4] for r in boxes]==expected.split(),(suffix,width,dx,dy,boxes)
                    assert "".join(str(r[6]) for r in boxes)==costs,(suffix,width,dx,dy,boxes)
                    assert all(r[5]=="top" and r[0]>=dx and r[1]>=dy for r in boxes)
            # A single navigation icon is insufficient, even with real portraits.
            for cy in ((180,300) if mode=="intel" else (276,400)):
                obscured=frame.copy()
                obscured[round((cy-48)*scale):round((cy+48)*scale),:round(145*scale)]=0
                assert locate(obscured) is None,(suffix,cy)
    for suffix in ("022044_960","022144_634","022629_226","022727_034"):
        assert locate(cv.imread(str(ROOT/"screenshots"/("20261230_"+suffix+".png")))) is None

def test_friends():
    for suffix,first in [("223749_306","風暴之主宰"),("204047_467","不屈毀滅者")]:
        frame=cv.imread(str(ROOT/"screenshots"/("20261229_"+suffix+".png")))
        for w in (frame.shape[1],900,960,1280,1440,1667,1920,2001,2454,2560):
            a=cv.resize(frame,(w,round(w*1110/2454)),interpolation=cv.INTER_AREA)
            for dx,dy in [(0,0),(32,0),(0,50)]:
                b=cv.copyMakeBorder(a,dy,dy,dx,dx,cv.BORDER_CONSTANT)
                marks=analyze(b)
                assert [r[4] for r in marks]==[first]+["不屈毀滅者"]*4,(suffix,w,marks)
                assert [r[5] for r in marks]==["right"]*4+["left"]
                assert all(abs((r[1]-dy)/w-y/2228)<.008 for r,y in zip(marks,(219,375,531,690,879)))
        for w in (980,1000):
            a=cv.resize(frame,(w,round(w*1110/2454)))
            b=cv.copyMakeBorder(a,25,25,73,73,cv.BORDER_CONSTANT)
            assert len(analyze(b))==5
        # Rows move with the scroll, the publish control stays at the bottom.
        a=cv.resize(frame,(2228,1008))
        a[200:790,1480:1620]=a[230:820,1480:1620].copy()
        assert len(analyze(a))==5
        a[185:840,1480:1620]=0
        assert len(analyze(a))==1

if __name__=="__main__":
    test_map()
    test_localized_maps()
    test_friends()
    print("PASS")

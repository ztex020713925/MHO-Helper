from unittest.mock import patch
from analyze import ROOT, TABLES, classify, grade_for_roll, analyze, cv, np

def test_roll_rules():
    # The same percentage changes meaning across Cost and level.
    assert grade_for_roll(10,1,361)==3
    assert grade_for_roll(10,4,361)==0
    assert grade_for_roll(1,1,181)==3
    assert grade_for_roll(10,1,181)==0
    assert grade_for_roll(10,3,850)==4
    assert grade_for_roll(1,3,292)==4
    assert grade_for_roll(1,1,999)==-1
    assert grade_for_roll(5,1,181)==-1
    # Never pick an arbitrary stat when a future data update creates a tie.
    with patch.dict(TABLES[1],{(1,"other"):(181,)}):
        assert grade_for_roll(1,1,181)==-1

def test_samples():
    for name,expected in [
        ("20261229_163150_841",[1,1,1,1,0,0,4,4]),
        ("20261229_163248_181",[0,2,0,1,3,0,2,1]),
        ("20261229_182720_853",[1,1]),
        ("20261229_182726_148",[3,0])
    ]:
        frame=cv.imread(str(ROOT/"screenshots"/(name+".png")))
        h,w=frame.shape[:2]
        for width in [w,900,960,1280,1440,1920,2400]:
            resized=cv.resize(frame,(width,round(h*width/w)),interpolation=cv.INTER_AREA)
            boxes=analyze(cv.copyMakeBorder(resized,18,25,39,43,cv.BORDER_CONSTANT))
            assert [b[-1] for b in boxes]==expected, (name,width,boxes)
    assert analyze(np.zeros_like(frame))==[]
    assert classify(10,1,"energy",361)==3 and classify(10,4,"energy",361)==0
    assert classify(10,3,"element",850)==classify(10,3,"energy",580)==4
    assert classify(1,1,"element",414)==classify(10,1,"element",415)==-1

def test_localized_cards():
    # Grades are checked against the displayed stats, in card and row order.
    # None means the English label wrapped, displacing or clipping the value.
    fixtures=[
        ("022044_960",[(0,None),(2,1),(0,None),(2,0)]), # EN Lv.1
        ("022144_634",[(1,2),(0,0),(2,2),(1,1)]),       # JA Lv.1
        ("022629_226",[(None,None)]), # EN Lv.1 Cost 4, displaced rows
        ("022654_586",[(None,None)]), # EN Lv.10 Cost 3, separate % line
        ("022705_766",[(2,1)]),       # EN Lv.10 Cost 4, 5.59 / 4.68
        ("022727_034",[(2,0)]),       # JA Lv.10 Cost 4, 5.59 / 3.46
        ("022730_377",[(2,2)]),       # JA Lv.10 Cost 3, 5.37 / 5.37
        ("022738_713",[(3,1)]),       # JA Lv.1 Cost 4, 3.62 / 2.41
        ("022741_946",[(3,2)]),       # JA Lv.1 Cost 4, 3.51 / 2.89
    ]
    for suffix,grades in fixtures:
        frame=cv.imread(str(ROOT/"screenshots"/("20261230_"+suffix+".png")))
        # Manually measured centres in the original 2463 x 1114 screenshots.
        xs,ys=([672,1044,1416,1788],[728,758]) if len(grades)==4 else ([1252],[758,796])
        expected=[(cx,cy,g) for cx,pair in zip(xs,grades,strict=True)
                  for cy,g in zip(ys,pair,strict=True) if g is not None]
        for width in (900,960,1280,1440,1920,2463):
            scale=width/2463
            resized=cv.resize(frame,(width,round(1114*scale)),interpolation=cv.INTER_AREA)
            for dx,dy in ((0,0),(39,18)):
                image=cv.copyMakeBorder(resized,dy,2*dy,dx,2*dx,cv.BORDER_CONSTANT)
                boxes=analyze(image)
                context=(suffix,width,dx,dy,boxes)
                assert all(len(b)==5 for b in boxes),context
                visible=[b for b in boxes if b[-1]>=0]
                assert [b[-1] for b in visible]==[g for _,_,g in expected],context
                for (x,y,w,h,_),(cx,cy,_) in zip(visible,expected,strict=True):
                    assert x<=dx+cx*scale<=x+w,context
                    assert abs(y+h/2-dy-cy*scale)<=10*scale+1,context

        if suffix=="022727_034":
            # Keep the gold frame intact but remove the level, Cost, or both stats.
            for x,y,w,h in [(1320,263,134,62),(1049,332,49,62),(1060,736,376,80)]:
                covered=frame.copy()
                covered[y:y+h,x:x+w]=128
                assert all(len(b)==5 and b[-1]<0 for b in analyze(covered)),(x,y)

def test_overview():
    # Real scrcpy captures. Warm scenery merges with the card's gold border.
    for suffix,grades in [("024352_634",[2,0]),("024414_650",[]),("024424_730",[0,0])]:
        frame=cv.imread(str(ROOT/"screenshots"/("20261230_"+suffix+".png")))
        for w in (900,960,1280,1440,1596,1920):
            resized=cv.resize(frame,(w,round(722*w/1596)),interpolation=cv.INTER_AREA)
            for dx,dy in ((0,0),(40,23)):
                image=cv.copyMakeBorder(resized,dy,dy,dx,dx,cv.BORDER_CONSTANT)
                boxes=analyze(image)
                assert [b[-1] for b in boxes]==grades,(suffix,w,dx,dy,boxes)
                for (x,y,bw,bh,_),cy in zip(boxes,(500,524)):
                    assert x<=dx+439*w/1596<=x+bw and y<=dy+cy*w/1596<=y+bh

if __name__=="__main__":
    test_roll_rules()
    test_samples()
    test_localized_cards()
    test_overview()
    print("PASS")


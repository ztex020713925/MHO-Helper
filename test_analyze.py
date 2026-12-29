from analyze import ROOT, classify, analyze, cv, np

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

if __name__=="__main__":
    test_samples()
    print("PASS")


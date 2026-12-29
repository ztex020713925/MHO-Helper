"""Recognize the scrolling Monster Intel panel. No network calls during play."""
from pathlib import Path
import cv2 as cv
import numpy as np

ROOT=Path(__file__).resolve().parent
with np.load(ROOT/"map_header.npz") as f:
    HEADER=f["header"]
    CROWN=f["crown"]
with np.load(ROOT/"panel_headers.npz") as f:
    REGION,FRIENDS=f["region"],f["friends"]
MAP_ICONS={}
if (ROOT/"map_icons.npz").is_file():
    with np.load(ROOT/"map_icons.npz") as f:
        for page in ("intel","region","priority"):
            if page not in f: continue
            MAP_ICONS[page]=list(zip(f[page+"_centers"],f[page],strict=True))
with np.load(ROOT/"daily.npz") as f:
    NAMES,ICONS,SETS,COSTS=(f[k] for k in ("names","features","sets","costs"))
GRAY=[cv.cvtColor(z,cv.COLOR_BGR2GRAY)[5:27,5:27] for z in ICONS]
MASK=np.max(np.abs(ICONS.astype(np.int16)-48),axis=3)>14
MASK[:,22:,:12]=False # Ignore the game's crown.
WEIGHT=MASK.astype(np.float32)/MASK.sum(axis=(1,2))[:,None,None]

# The star, level and notification dot overlap the outer rim in the friends list.
INNER=MASK.copy()
INNER[:,24:,:]=False
INNER[:,:6,:]=False
INNER[:,:,:5]=False
INNER[:,:,27:]=False
INNER_WEIGHT=INNER.astype(np.float32)/INNER.sum(axis=(1,2))[:,None,None]

# Non-ranked monsters have set information only (mhfg.quest/visages).
EXTRA={"GreatJagras_LightingStone":"引導","Pukei":"恩賜+守護","PukeiPukei_LightingStone":"猛力+恩賜",
       "Anjanath":"武技","Anjanath_LightingStone":"猛力","Rathalos":"武技+引導",
       "Odogaron_LightingStone":"猛力+武技","Diablos":"守護","Paolumu":"猛力+共鳴",
       "PinkRathian":"武技","BlackDiablos_LightingStone":"共鳴"}

def viewport(frame):
    h,w=frame.shape[:2]
    # Pillarboxing and letterboxing when resizing the mirrored phone.
    # Mirroring can leave black bars on both axes.
    xs=np.flatnonzero(frame[h//4:3*h//4:max(1,h//12)].max(axis=(0,2))>6)
    ys=np.flatnonzero(frame[:,w//4:3*w//4:max(1,w//12)].max(axis=(1,2))>6)
    if not xs.size or not ys.size: return
    ox,oy=int(xs[0]),int(ys[0])
    w,h=int(xs[-1])-ox+1,int(ys[-1])-oy+1
    scale=min(w/2454,h/1110)
    if scale<.29: return
    dx,dy=ox+round((w-2454*scale)/2),oy+round((h-1110*scale)/2)
    return dx,dy,scale

def locate(frame):
    bounds=viewport(frame)
    if bounds is None: return
    dx,dy,scale=bounds
    patch=frame[dy:dy+round(115*scale),dx:dx+round(480*scale)]
    patch=cv.resize(cv.cvtColor(patch,cv.COLOR_BGR2GRAY),(240,58),interpolation=cv.INTER_AREA)
    _,score,_,(x,y)=cv.minMaxLoc(cv.matchTemplate(patch,HEADER,cv.TM_CCOEFF_NORMED))
    if score>.72:
        return dx+(0 if abs(2*x-175)<=2 else round((2*x-175)*scale)),dy+round((2*y-32)*scale),scale,"intel"

    # Only match the stable title text, excluding names, counts and avatars.
    for title,px,py,mode in [(REGION,316,198,"region"),(FRIENDS,1460,132,"friends")]:
        factor=scale*2454/2228
        rows,cols=title.shape
        x0=dx+round((px-16)*factor)
        y0=dy+round((py-12)*factor)
        part=frame[y0:dy+round((py+2*rows+12)*factor),x0:dx+round((px+2*cols+16)*factor)]
        probe=cv.resize(cv.cvtColor(part,cv.COLOR_BGR2GRAY),(cols+16,rows+12),interpolation=cv.INTER_AREA)
        if cv.matchTemplate(probe,title,cv.TM_CCOEFF_NORMED).max()>.70:
            return dx,dy,scale,mode

    # Localized map titles vary in length. Require both navigation icons,
    # including the highlighted tab, before interpreting portraits as a map.
    if MAP_ICONS:
        strip=frame[dy:dy+round(450*scale),dx:dx+round(144*scale)]
        nav=cv.resize(cv.cvtColor(strip,cv.COLOR_BGR2GRAY),(144,450),interpolation=cv.INTER_AREA)
        for mode,anchors in MAP_ICONS.items():
            if all(cv.matchTemplate(nav[y-50:y+50,x-50:x+50],icon,
                                    cv.TM_CCOEFF_NORMED).max()>.80 for (x,y),icon in anchors):
                # Both tabs in Monster Intel use the same portrait columns.
                return dx,dy,scale,"intel" if mode=="priority" else mode

def recognize(frame,debug=False):
    origin=locate(frame)
    if origin is None: return None
    dx,dy,s,mode=origin
    boxes=[]
    # Coordinates are relative to the active 2454 x 1110 viewport.
    if mode=="friends":
        columns=[(1704,198,926,86),(1986,962,1087,86)]
    else:
        columns=[(cx,285 if mode=="region" else 195,1058,104) for cx in (293,431,568)]
    for cx,start,end,size in columns:
        x=dx+round((cx-size/2)*s)
        width=round(size*s)
        y0=dy+round(start*s)
        strip=frame[y0:dy+round(end*s),x:x+width]
        if strip.size==0: continue
        height=266 if mode=="intel" else round((end-start)*32/size)
        length=height-31
        small=cv.resize(strip,(32,height),interpolation=cv.INTER_AREA)
        gray=cv.cvtColor(small,cv.COLOR_BGR2GRAY)
        # Search in one dimension, independent of header count, scroll and row order.

        # The lower part of a highlighted tile has a gold gradient and crown.
        weights=WEIGHT
        if mode=="friends":
            weights=INNER_WEIGHT
            scores=np.array([cv.matchTemplate(gray[:,5:27],z[1:19],cv.TM_CCOEFF_NORMED).ravel()[6:6+length] for z in GRAY])
        else:
            scores=np.array([cv.matchTemplate(gray[:,5:27],z,cv.TM_CCOEFF_NORMED).ravel()[5:5+length] for z in GRAY])
        if mode!="friends" and np.any((small[:,28,2]>155)&(small[:,28,1]>120)):
            upper=np.array([cv.matchTemplate(gray[:,5:27],z[:15],cv.TM_CCOEFF_NORMED).ravel()[5:5+length] for z in GRAY])
            scores=np.maximum(scores,upper)
            # Dark Lavasioth on the highlighted gold background has inverse contrast.
            for k in np.flatnonzero(NAMES=="熔岩龍"):
                crown=cv.matchTemplate(gray[:,5:27],CROWN,cv.TM_CCOEFF_NORMED).ravel()[5:5+length]
                scores[k]=np.maximum(scores[k],np.where(crown>.75,crown,0))
        peaks=scores.max(axis=0)
        spacing=46 if mode=="friends" else 24
        while peaks.max()>.42:
            pos=int(peaks.argmax())
            peak=float(peaks[pos])
            peaks[max(0,pos-spacing):pos+spacing+1]=0
            # Crown backgrounds can displace the correlation maximum by several pixels.
            best=999
            for offset in range(max(0,pos-2),min(length,pos+3)):
                tile=small[offset:offset+32]
                candidates=np.flatnonzero(scores[:,offset]>.38)
                if not candidates.size: continue
                errors=(np.abs(ICONS[candidates].astype(np.int16)-tile).mean(axis=3)*weights[candidates]).sum(axis=(1,2))
                k=int(errors.argmin())
                if errors[k]<best:
                    best,idx,center=errors[k],int(candidates[k]),offset
                    margin=np.partition(errors,1)[1]-best if errors.size>1 else float("inf")
            if best>(46 if mode=="friends" else 40): continue
            pos=center
            y=y0+round(pos*strip.shape[0]/height)
            if debug: print(cx,y,NAMES[idx],round(peak,2),round(float(best),1),round(float(scores[idx,pos]),2))
            if mode=="friends":
                if scores[idx,pos]<.58: continue
            else:
                # The gold background and resampling can increase color error.
                # Require a strong shape match and a clear color winner.
                if best>35 and (scores[idx,pos]<.80 or margin<3): continue
                if scores[idx,pos]<.60 and best>21: continue
            sets=str(SETS[idx]) or EXTRA.get(NAMES[idx],"")
            if sets:
                if mode=="friends":
                    # Send actual portrait bounds and the free side for the icon tray.
                    boxes.append((x,y,width,width,sets,"right" if cx==1704 else "left"))
                else:
                    boxes.append((x,y,width,width,sets,"top",int(COSTS[idx])))
    return sorted(boxes,key=lambda b:(b[1]//max(1,round(15*s)),b[0]))



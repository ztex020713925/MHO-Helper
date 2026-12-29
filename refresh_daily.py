"""Refresh local recognition descriptors from the read-only daily sheet."""
from concurrent.futures import ThreadPoolExecutor
from io import BytesIO
from pathlib import Path
import re
import requests
import openpyxl
import cv2 as cv
import numpy as np

import os
SHEET_ID=os.getenv("MHO_SHEET_ID","")
ROOT=Path(__file__).resolve().parent

# MHFG Visages directory, for additional monsters absent from the daily sheet.
EXTRA_COST={"GreatJagras_LightingStone":4,"Pukei":3,"PukeiPukei_LightingStone":3,
            "Anjanath":3,"Anjanath_LightingStone":3,"Rathalos":3,"Odogaron_LightingStone":4,
            "Diablos":4,"Paolumu":4,"PinkRathian":4,"BlackDiablos_LightingStone":3}

def read_costs(rows,names):
    if rows[0][5]!="Cost": raise ValueError("Expected Cost column")
    costs=dict(EXTRA_COST)
    for row in rows[1:]:
        if not row[3] or not row[2]: continue
        value=float(row[5])
        if value not in (1,3,4) or costs.setdefault(row[3],int(value))!=value:
            raise ValueError("Invalid or conflicting cost: "+str(row[3]))
    return np.array([costs[n] for n in names],dtype=np.uint8)

def descriptor(link):
    r=requests.get(link,timeout=15)
    r.raise_for_status()
    im=cv.imdecode(np.frombuffer(r.content,np.uint8),cv.IMREAD_UNCHANGED)
    if im is None or im.shape[2]!=4: raise ValueError(link)
    # Small color descriptors for comparison only
    im=im.astype(np.float32)
    im[:,:,:3]=(im[:,:,:3]-48)*(im[:,:,3:]/255)+48
    return cv.resize(im[:,:,:3],(32,32),interpolation=cv.INTER_AREA).astype(np.uint8)

def refresh():
    if not re.fullmatch(r"[A-Za-z0-9_-]+",SHEET_ID):
        raise ValueError("Set MHO_SHEET_ID to your public Google Sheet ID")
    response=requests.get(f"https://docs.google.com/spreadsheets/d/{SHEET_ID}/export?format=xlsx",timeout=15)
    response.raise_for_status()
    sheet=openpyxl.load_workbook(BytesIO(response.content),read_only=False)["每日刷怪"]
    rows=list(sheet.values)
    if rows[0][2:4]!=("遊戲圖示","魔物") or rows[0][6]!="可出套裝": raise ValueError("Unexpected columns")
    entries={}
    sets={}
    for _,_,formula,name,*rest in rows[1:]:
        if name in entries: continue
        if not formula: continue
        link=re.match(r'=IMAGE\("(https://www\.mhfg\.quest/images/monsters/[A-Za-z0-9_]+\.png)"',formula)
        if not link or not re.fullmatch(r"[一-鿿]+(?:／[一-鿿]+)?",rest[2]): raise ValueError(name)
        entries[name]=link[1]
        sets[name]=rest[2].replace("／","+")
    if len(entries)<30: raise ValueError("Incomplete data")
    for stem in EXTRA_COST:
        link=f"https://www.mhfg.quest/images/monsters/MonsterIcon_{stem}.png"
        if link not in entries.values():
            entries[stem]=link
    links=list(entries.values())
    with ThreadPoolExecutor(5) as pool:
        features=list(pool.map(descriptor,links))
    temp=ROOT/"daily.tmp.npz"
    np.savez_compressed(temp,costs=read_costs(rows,entries),names=list(entries),features=features,sets=[sets.get(k,"") for k in entries])
    temp.replace(ROOT/"daily.npz")

if __name__=="__main__": refresh()


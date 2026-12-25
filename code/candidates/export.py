# ---------------- CONFIG ----------------
OUT="candidates.csv"
SENSE={"T01":"The female that they (f.) resemble, we do not want / love.","T02":"She said: the one (f.) they (f.) resemble, we do not want / love.","T03":"The small well that I have; the work which (is) not ... (end unclear)","T04":"This small well that has no work which ... (end unclear)","T05":"They hit him ... who has no work which ... (end unclear)","T09":"A female; they (f.) give birth; we do not want / love.","T13":"A female, living, his / hers; we do not want / love.",
"N01":"TNT, DRN, of (the) TWRNR","N02":"TNTDR, son of NT, son of RNR","N03":"TNTDRN of (the) TWRNR","N04":"TNTDR (and) LNT, son of RNR","N06":"TNTDR, son of RNR, son of TN","N07":"TNTDR, son of NTWRNR","N08":"RNR, son of TNT, of (the) TDRN",
"M01":"TNT, who is at my place; the work which (is) not ... (end unclear)","M02":"TNT, whom they (f.) resemble, we do not want / love.","M03":"TNT, who has no work which ... (end unclear)","M04":"TNTD, who has no work which ... (end unclear)","M05":"TNTDR, who has the work which (is) not ... (end unclear)","M06":"TN, the one (f.) whom they (f.) resemble, we do not want / love.","M13":"TNT, his / her DRN; we do not want / love.","M15":"TNTDR: there are some we do not want / love."}
# ----------------------------------------
import json,csv
o=json.load(open("candidates.json")); N={"text":"Normal text","names":"Names","mixed":"Mixed"}
with open(OUT,"w",newline="",encoding="utf-8") as f:
    w=csv.writer(f); w.writerow(["ID","Case","Language","Reading","Possible sense","Word by word","Division of the signs","Weight in its case","Changes to the preferred signs","Other words for the same signs","Similar known names","Linguist's verdict","Linguist's note"])
    for r in o: w.writerow([r["id"],N[r["case"]],r["lang"],r["reading"],SENSE.get(r["id"],""),r["meaning"],r["cuts"],round(r["share"],4),r["change"][:1].upper()+r["change"][1:],r["alt"],r["names"],"",""])

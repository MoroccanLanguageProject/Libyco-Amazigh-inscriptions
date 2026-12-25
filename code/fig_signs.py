# ---------------- CONFIG ----------------
DPI=200; BLUE="#2a78d6"; GRAY="#c3c2b7"; INK="#0b0b0b"; SUB="#52514e"; BG="#fcfcfb"
# ----------------------------------------
import json,numpy as np,matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
plt.rcParams.update({"font.family":"DejaVu Sans","figure.facecolor":BG,"axes.facecolor":BG,"text.color":INK})
# Figure 1: schematic of the signs with letters
f,ax=plt.subplots(figsize=(9,5.4)); ax.set_xlim(0,11.6); ax.set_ylim(-.9,7.7); ax.axis("off")
def seg(x,y,dx,dy): ax.plot([x-dx,x+dx],[y-dy,y+dy],color=INK,lw=3.2,solid_capstyle="round")
def sign(k,x,y):
    if k=="V": seg(x-.13,y,-.13,.27); seg(x+.13,y,.13,.27)
    if k=="A": seg(x-.13,y,.13,.27); seg(x+.13,y,-.13,.27)
    if k=="+": seg(x,y,.24,0); seg(x,y,0,.26)
    if k=="-": seg(x,y,.26,0)
    if k=="=": seg(x,y+.12,.26,0); seg(x,y-.12,.26,0)
    if k=="||": seg(x-.12,y,0,.26); seg(x+.12,y,0,.26)
    if k=="O": ax.add_patch(plt.Circle((x,y),.24,fill=False,lw=3.2,ec=INK))
    if k=="[]": ax.add_patch(plt.Rectangle((x-.23,y-.23),.46,.46,fill=False,lw=3.2,ec=INK))
L=[("V","start sign or D"),("+","T"),("-","N"),("+","T"),("A","D"),("O","R"),("=","L (strokes across the line)")]
R=[("V","start sign or D"),("-","N"),("+","T"),("||","W (strokes along the line)"),("O","R"),("-","N"),("[]","R (or B, M)")]
for x0,ti,S in ((1.3,"Line 1 (left)",L),(7.2,"Line 2 (right)",R)):
    ax.text(x0-.3,7.35,ti,fontsize=12,fontweight="bold")
    for i,(k,l) in enumerate(S):
        sign(k,x0,i*1.0+.2); hi=k in("=","||","[]"); ax.text(x0+.65,i*1.0+.2,l,va="center",fontsize=11,color=INK if hi or len(l)<3 else SUB,fontweight="bold" if hi or len(l)<3 else "normal")
    ax.annotate("",xy=(x0-.75,6.5),xytext=(x0-.75,-.05),arrowprops=dict(arrowstyle="-|>",color=SUB,lw=1.4))
ax.text(.05,-.75,"Lines straightened. Arrows show the reading direction, bottom to top.",fontsize=9.5,color=SUB)
f.savefig("fig_signs.png",dpi=DPI,bbox_inches="tight"); plt.close(f)

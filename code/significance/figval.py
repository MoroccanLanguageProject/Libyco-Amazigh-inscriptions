# ---------------- CONFIG ----------------
IN="baseline.json"; OUT="fig_validation.png"; DPI=200
COL={"F1":"#2a78d6","word":"#1baf7a","sent":"#eda100"}; INK="#0b0b0b"; MUT="#6b6a66"; GRID="#e5e4e0"
# ----------------------------------------
import json,matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as p
p.rcParams["font.family"]="DejaVu Sans"; D=json.load(open(IN))
f,A=p.subplots(1,2,figsize=(9.2,4),sharey=True)
for ax,l,n in zip(A,"ST",("Southern Tamazight","Tuareg")):
    d=[x for x in D if x["l"]==l]; X=[x["L"] for x in d]
    ax.axvline(12,color="#c9c8c3",lw=8,alpha=.35,zorder=0)
    for k,lab in (("F1","Word boundaries (F1)"),("word","Words correct"),("sent","Whole sentence correct")):
        y=[100*x[k] for x in d]; ax.plot(X,y,color=COL[k],lw=2,marker="o",ms=7,mec="white",mew=1.5,label=lab)
        ax.annotate(f"{y[1]:.0f}%",(12,y[1]),xytext=(0,9),textcoords="offset points",ha="center",color=INK,fontsize=9)
    ax.plot(X,[100*x["F1rand"] for x in d],color=MUT,lw=1.5,ls=(0,(4,3)),label="Boundaries placed at random (F1)")
    ax.set_title(n,loc="left",fontsize=11,color=INK,weight="bold"); ax.set_xticks(X); ax.set_ylim(0,100); ax.set_yticks(range(0,101,25)); ax.set_yticklabels([f"{v}%" for v in range(0,101,25)])
    ax.set_xlabel("Length of the text (consonants)",color=MUT,fontsize=9.5); ax.grid(axis="y",color=GRID,lw=.8); ax.set_axisbelow(True); ax.tick_params(colors=MUT,length=0,labelsize=9)
    for s in ax.spines.values(): s.set_visible(False)
A[0].text(12,3,"Tazzarine",ha="center",fontsize=8.5,color=MUT)
h,b=A[0].get_legend_handles_labels(); f.legend(h,b,ncol=2,loc="upper center",frameon=False,fontsize=9.5,labelcolor=INK)
f.tight_layout(rect=(0,0,1,.87)); f.savefig(OUT,dpi=DPI,facecolor="white")

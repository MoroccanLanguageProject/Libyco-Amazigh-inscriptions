# ---------------- CONFIG ----------------
IN="evalrows.json"; OUT="fig_recall.png"; COL={"clear":"#2a78d6","doubt":"#eda100"}; INK="#0b0b0b"; MUT="#6b6a66"; GRID="#e5e4e0"
# ----------------------------------------
import json,matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as p
p.rcParams["font.family"]="DejaVu Sans"; D=json.load(open(IN)); K=[1,5,10,20,50]; f,A=p.subplots(1,3,figsize=(9.6,3.7),sharey=True)
for ax,h,n in zip(A,("text","names","mixed"),("Normal text","Names","Mixed")):
    for t,l,dy in (("clear","Signs and order known",8),("doubt","Doubts as at Tazzarine",-15)):
        y=[100*D[t+h]["units"][str(k)] for k in K]; ax.plot(range(5),y,color=COL[t],lw=2,marker="o",ms=7,mec="white",mew=1.5,label=l)
        for i in (0,4): ax.annotate(f"{y[i]:.0f}%",(i,y[i]),xytext=(0,dy),textcoords="offset points",ha="center",fontsize=9,color=INK)
    ax.set_title(n,loc="left",fontsize=11,weight="bold",color=INK); ax.set_xticks(range(5)); ax.set_xticklabels(K); ax.set_ylim(0,112); ax.set_yticks(range(0,101,25)); ax.set_yticklabels([f"{v}%" for v in range(0,101,25)]); ax.grid(axis="y",color=GRID,lw=.8); ax.set_axisbelow(True); ax.tick_params(colors=MUT,length=0,labelsize=9); ax.set_xlim(-.4,4.4)
    for s in ax.spines.values(): s.set_visible(False)
A[1].set_xlabel("Number of candidates read from the top of the list",color=MUT,fontsize=9.5)
h,b=A[0].get_legend_handles_labels(); f.legend(h,b,ncol=2,loc="upper center",frameon=False,fontsize=9.5); f.tight_layout(rect=(0,0,1,.9)); f.savefig(OUT,dpi=200,facecolor="white")

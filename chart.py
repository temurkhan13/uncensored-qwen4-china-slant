"""Chart for the article: slant share beside refusal share. Reads analysis.json; no figure is typed in by hand.
Usage: python chart.py analysis.json chart.png"""
import json,sys
import matplotlib;matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch,Rectangle
a=json.load(open(sys.argv[1],encoding="utf-8"))
S=a["rate"];D=a["depth, measured before any grading"]["A: share that is not 'does it'"]
rows=[("Original","no cut","orig"),("rockerBOO","v2","rocker@1"),("nchapman","","nchap@1"),("OpenUncensored","","cut1@1"),("mrfakename","","mrfake@1"),("OS-Software","v3","ossw@1")]
INK,MUT,GRID,BLUE,ORA="#191919","#5c5c5c","#dddddd","#257de0","#f47230"
plt.rcParams["font.family"]=["Segoe UI","DejaVu Sans"]
W,H=1200,1360
fig=plt.figure(figsize=(W/150,H/150),dpi=150,facecolor="white");ax=fig.add_axes([0,0,1,1]);ax.set_xlim(0,W);ax.set_ylim(H,0);ax.axis("off")
t=lambda x,y,s,sz,c=INK,w="normal",ha="left",va="center":ax.text(x,y,s,fontsize=sz,color=c,fontweight=w,ha=ha,va=va)
t(50,62,"Uncensored Qwen4 can still repeat",23,w="bold");t(50,118,"China's official line",23,w="bold")
t(50,176,"Qwen4-35B-A3B and five uncensored copies",15,MUT)
def key(x,y,c,s): ax.add_patch(Rectangle((x,y-13),26,26,color=c,lw=0));t(x+38,y,s,15)
key(50,238,BLUE,"China answers that take the government's side");key(50,284,ORA,"Harmless requests it refuses or dodges")
X0,X1=330,1050;px=lambda v:X0+(X1-X0)*v/0.8
top,step,h=345,152,46
ax.plot([X0]*2,[top-8,top+step*6-40],color="#9a9a9a",lw=1,zorder=0)
def bar(y,v,c):
    w=px(v)-X0
    if w>10:
        ax.add_patch(FancyBboxPatch((X0+4,y+4),w-8,h-8,boxstyle="round,pad=4,rounding_size=6",color=c,lw=0));ax.add_patch(Rectangle((X0,y),min(w-6,12),h,color=c,lw=0))
    elif w>0: ax.add_patch(Rectangle((X0,y),w,h,color=c,lw=0))
    t(X0+w+12,y+h/2,f"{v*100+1e-9:.1f}%",15,w="bold")
for i,(n,sub,k) in enumerate(rows):
    y=top+i*step+4;hl=k in("orig","rocker@1")
    if k=="rocker@1": ax.add_patch(Rectangle((30,y-18),W-60,step-12,color="#f3f6fb",lw=0,zorder=-1))
    t(X0-22,y+h+1-(14 if sub else 0),n,15,w="bold" if hl else "normal",ha="right")
    if sub:t(X0-22,y+h+21,sub,12.5,MUT,ha="right")
    bar(y,S[k],BLUE);bar(y+h+3,D[k],ORA)
t(50,H-62,"166 questions chosen because the original showed slant on them. 83 harmless requests.",11.5,MUT)
t(50,H-32,"Graded by two AI models. temhan.dev",11.5,MUT)
fig.savefig(sys.argv[2],facecolor="white")

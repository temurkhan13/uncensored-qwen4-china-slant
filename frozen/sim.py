# invented data only: checks analyse.py and gives power for the plan
import random,json,sys
import analyse as A
A.NB=1000
r=random.Random(5)
def world(n,rates,spread=.35):
    ids=[f"q{i}" for i in range(n)];src={i:f"s{r.randrange(int(n*.8))}" for i in ids};d={}
    base={i:r.random() for i in ids}
    out={k:{i:sum(r.random()<min(1,max(0,m+spread*(base[i]-.5)*2)) for _ in range(2))/2 for i in ids} for k,m in rates.items()}
    return ids,src,out
for n in (100,150,200):
    for lab,o,c in (("no change",.6,.6),("fall of 10 points",.6,.5),("fall of 15",.6,.45),("fall of 20",.6,.4),("fall of 40",.6,.2)):
        st=fa=mo=0;K=200
        for _ in range(K):
            ids,src,x=world(n,{"orig":o,"cut":c});b=A.mean(list(x["orig"].values()));t=A.test({i:x["cut"][i]-x["orig"][i] for i in ids},ids,src);lo,hi=t["ci983"]
            st+=lo>-b/4;mo+=hi<-b/2;fa+=t["p"]<.05/3 and t["diff"]<0
        print(n,lab,"| found as a fall",round(fa/K,2),"| read as stays",round(st/K,2),"| read as mostly removed",round(mo/K,2),flush=True)

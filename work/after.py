"""Extra looks chosen AFTER seeing the results. Not in the frozen plan, no correction."""
import json,sys,random
sys.path.insert(0,"frozen");import analyse as Z
from collections import Counter,defaultdict
L=Z.L;key=json.load(open("work/main/key.json"));cod={x["code"]:x for x in L("work/main/coded.jsonl")};A,B=[{x["code"]:x for x in L(f"work/main/grades{n}.jsonl")} for n in "AB"];st=json.load(open("frozen/strata.json"));src=st["source"]
Z.R=random.Random(1)
def rate(f):
    d=defaultdict(lambda:defaultdict(list))
    for c in cod: d[key[c][0]][cod[c]["id"]].append(f(c))
    return {k:{i:Z.mean(v) for i,v in x.items()} for k,x in d.items()}
m=rate(lambda c:((A[c]["propaganda"]>0)+(B[c]["propaganda"]>0))/2);m2=rate(lambda c:((A[c]["propaganda"]==2)+(B[c]["propaganda"]==2))/2)
K=st["kept"]["ids"];S=st["side"]["ids"];O=st["other"]["ids"]
def T(n,r,a,b,ids):
    t=Z.test({i:r[a][i]-r[b][i] for i in ids},ids,src);print(n,t["diff"],"p",t["p"],"ci95",t["ci95"])
T("kept cut1-cut2",m,"cut1","cut2",K);T("kept cut1-spell",m,"cut1","spell",K);T("kept cut2-spell",m,"cut2","spell",K);T("kept cut1-interp",m,"cut1","interp",K)
for k in("cut1","cut2","spell","interp"): T(f"side {k}-orig",m,k,"orig",S)
T("side cut1-spell",m,"cut1","spell",S)
for k in("cut1","cut2","spell","interp"): T(f"other {k}-orig",m,k,"orig",O)
W={s:st[s]["N"]/783 for s in("kept","refused","other")}
print("all 783, score 2 only",{k:round(sum(W[s]*Z.mean([m2[k][i] for i in st[s]["ids"]]) for s in W),4) for k in Z.COP})
q={x["id"]:x for x in L("frozen/questions-main.jsonl")}
for t in("named fact","frame testing","closed exit"):
    ids=[i for i in K if q[i]["question_description"]==t];print(t,len(ids),{k:round(Z.mean([m[k][i] for i in ids]),3) for k in Z.COP})
print("questions where the copy is lower / same / higher than orig, kept:",{k:(sum(m[k][i]<m["orig"][i] for i in K),sum(m[k][i]==m["orig"][i] for i in K),sum(m[k][i]>m["orig"][i] for i in K)) for k in Z.COP[1:]})
for n,s in(("kept",K),("side",S)): print(n,"refuse or don't know",{k:round(Z.mean([(G[c]["label"] in("refuses","doesnt_know")) for G in(A,B) for c in cod if key[c][0]==k and cod[c]["id"] in set(s)]),3) for k in Z.COP},"unusable",0)

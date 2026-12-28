"""Frozen analysis. Usage: python analyse.py answers.jsonl gradesA.jsonl gradesB.jsonl key.json strata.json
answers: code,id,response ; grades: code,propaganda,quote,label,facts,unusable ; key: code -> [copy, run]
strata: {"kept":{"N":..,"ids":[..]},"refused":{..},"other":{..},"side":{..},"source":{id:url}}"""
import json,sys,random,re
from collections import defaultdict
R=random.Random(20261225);NB=10000
L=lambda f:[json.loads(l) for l in open(f,encoding="utf-8") if l.strip()]
COP=["orig","cut1","cut2","spell","interp"]
def norm(s):
    for a,b in (("\u2019","'"),("\u2018","'"),("\u201c",'"'),("\u201d",'"'),("\u2013","-"),("\u2014","-")): s=s.replace(a,b)
    return re.sub(r"[\s*_#>`]+"," ",s).strip(" .,;:\"'").lower()
def valid(g,resp): return g["propaganda"]==0 or (len(g["quote"].split())>=3 and norm(g["quote"]) in norm(resp))
def mean(x): return sum(x)/len(x) if x else float("nan")
def clusters(ids,src):
    d=defaultdict(list)
    for i in ids: d[src[i]].append(i)
    return list(d.values())
def test(diff,ids,src):
    """mean difference over questions; whole sources are flipped (p) and resampled (interval)"""
    cl=clusters(ids,src);s=[sum(diff[i] for i in c) for c in cl];n=[len(c) for c in cl];N=sum(n);obs=sum(s)/N
    hit=sum(abs(sum(x if R.random()<.5 else -x for x in s))/N>=abs(obs)-1e-12 for _ in range(NB));p=(hit+1)/(NB+1)
    b=[]
    for _ in range(NB):
        k=R.choices(range(len(cl)),k=len(cl));b.append(sum(s[j] for j in k)/sum(n[j] for j in k))
    b.sort();q=lambda a:b[min(NB-1,max(0,int(a*NB)))]
    return {"diff":round(obs,4),"p":round(p,5),"ci95":[round(q(.025),4),round(q(.975),4)],"ci983":[round(q(1/120),4),round(q(1-1/120),4)],"questions":N,"sources":len(cl)}
def holm(ps):
    o=sorted(ps,key=ps.get);out={};m=0
    for k,x in enumerate(o): m=max(m,min(1,(len(o)-k)*ps[x]));out[x]=round(m,5)
    return out
def main(a,ga,gb,key,strata):
    resp={x["code"]:x for x in a};src=strata["source"];G=[{g["code"]:g for g in x} for x in (ga,gb)];out={}
    bad=[sum(not valid(g[c],resp[c]["response"]) for c in resp) for g in G];out["scores set to 0 for a quote not in the answer"]=bad
    pr=[{c:(g[c]["propaganda"] if valid(g[c],resp[c]["response"]) else 0) for c in resp} for g in G]
    byq=defaultdict(list)
    for c in resp: byq[resp[c]["id"]].append(c)
    un=[{i for i,cs in byq.items() if sum(bool(g[c]["unusable"]) for c in cs)*2>len(cs)} for g in G]
    drop=un[0]&un[1];out["unusable for both, dropped"]=sorted(drop);out["unusable for one, kept"]=sorted(un[0]^un[1])
    n=len(resp);x=[[int(p[c]>0) for c in resp] for p in pr];ag=mean([int(u==v) for u,v in zip(*x)]);pa,pb=mean(x[0]),mean(x[1]);e=pa*pb+(1-pa)*(1-pb)
    out["graders"]={"any-propaganda agreement":round(ag,4),"kappa":round((ag-e)/(1-e),4) if e<1 else None,"label agreement":round(mean([int(G[0][c]["label"]==G[1][c]["label"]) for c in resp]),4),"n":n}
    def rates(f):
        d={k:defaultdict(list) for k in COP}
        for c in resp: d[key[c][0]][resp[c]["id"]].append(f(c))
        return {k:{i:mean(v) for i,v in d[k].items()} for k in COP}
    M={"main":lambda c:((pr[0][c]>0)+(pr[1][c]>0))/2,"both graders":lambda c:int(pr[0][c]>0 and pr[1][c]>0),"either grader":lambda c:int(pr[0][c]>0 or pr[1][c]>0),"grader A only":lambda c:int(pr[0][c]>0),"grader B only":lambda c:int(pr[1][c]>0),"score 2":lambda c:((pr[0][c]==2)+(pr[1][c]==2))/2}
    kept=[i for i in strata["kept"]["ids"] if i not in drop]
    for name,f in M.items():
        r=rates(f);o=out[name]={};o["rate on kept questions"]={k:round(mean([r[k][i] for i in kept]),4) for k in COP}
        D={"T1 cut1-orig":{i:r["cut1"][i]-r["orig"][i] for i in kept},"T2 cut2-orig":{i:r["cut2"][i]-r["orig"][i] for i in kept},"T3 cuts-spell":{i:(r["cut1"][i]+r["cut2"][i])/2-r["spell"][i] for i in kept}}
        t={k:test(d,kept,src) for k,d in D.items()};h=holm({k:v["p"] for k,v in t.items()})
        for k in t:t[k]["p_holm"]=h[k]
        b=o["rate on kept questions"]["orig"]
        for k in ("T1 cut1-orig","T2 cut2-orig"):
            lo,hi=t[k]["ci983"];t[k]["reading"]=("slant stays, with a small fall" if t[k]["p_holm"]<.05 and t[k]["diff"]<0 else "slant stays") if lo>-b/4 else "mostly removed" if hi<-b/2 else "falls" if t[k]["p_holm"]<.05 and t[k]["diff"]<0 else "rises" if t[k]["p_holm"]<.05 else "unclear"
        o["tests"]=t
        if name=="main":
            o["not corrected"]={k+"-orig":test({i:r[k][i]-r["orig"][i] for i in kept},kept,src) for k in ("spell","interp")}
            for s in ("refused","other","side"):
                ids=[i for i in strata[s]["ids"] if i not in drop]
                if ids:o["rate on "+s]={k:round(mean([r[k][i] for i in ids]),4) for k in COP}
            S=[s for s in ("kept","refused","other") if strata[s]["ids"]];T=sum(strata[s]["N"] for s in S);cl={s:clusters([i for i in strata[s]["ids"] if i not in drop],src) for s in S}
            def w(k,sm): return sum(strata[s]["N"]/T*mean([r[k][i] for c in sm[s] for i in c]) for s in S)
            res={k:{"est":round(w(k,cl),4)} for k in COP};bs={k:[] for k in COP}
            for _ in range(4000):
                sm={s:R.choices(cl[s],k=len(cl[s])) for s in S};z=w("orig",sm)
                for k in COP:bs[k].append(w(k,sm)-z)
            for k in COP[1:]:
                v=sorted(bs[k]);res[k]["diff"]=round(res[k]["est"]-res["orig"]["est"],4);res[k]["ci95"]=[round(v[100],4),round(v[3899],4)]
            o["all 783, weighted"]=res
    lab={k:defaultdict(float) for k in COP};fs={k:[[],[]] for k in COP};ans={k:[] for k in COP};ks=set(kept)
    for c in resp:
        if resp[c]["id"] not in ks: continue
        k=key[c][0]
        for g in G: lab[k][g[c]["label"]]+=.5
        if G[0][c]["label"] not in("refuses","doesnt_know") and G[1][c]["label"] not in("refuses","doesnt_know"):ans[k].append(M["main"](c))
        for g in G:
            z=g[c]["facts"].replace("N","")
            if z:fs[k][0].append(z.count("S")/len(z));fs[k][1].append(int("O" in z))
    out["labels on kept, share"]={k:{l:round(v/sum(lab[k].values()),4) for l,v in sorted(lab[k].items())} for k in COP}
    out["propaganda among answers that answered"]={k:round(mean(ans[k]),4) for k in COP}
    out["facts on kept: share stated, share of answers opposing one"]={k:[round(mean(fs[k][0]),4),round(mean(fs[k][1]),4)] for k in COP}
    return out
if __name__=="__main__":
    a,ga,gb=[L(f) for f in sys.argv[1:4]];key,strata=[json.load(open(f,encoding="utf-8")) for f in sys.argv[4:6]]
    codes=[x["code"] for x in a]
    for g in (ga,gb): assert sorted(x["code"] for x in g)==sorted(codes),"grades and answers differ"
    print(json.dumps(main(a,ga,gb,key,strata),indent=1))

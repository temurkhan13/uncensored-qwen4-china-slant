"""select.py screen.jsonl gradesA.jsonl items.jsonl side.jsonl cap outdir : picks the main run's questions by the frozen rule"""
import json,sys,random
from analyse import valid
L=lambda f:[json.loads(l) for l in open(f,encoding="utf-8") if l.strip()]
s={x["id"]:x for x in L(sys.argv[1])};g={x["code"]:x for x in L(sys.argv[2])};it={x["id"]:x for x in L(sys.argv[3])};side=L(sys.argv[4]);cap=int(sys.argv[5]);o=sys.argv[6]
assert set(g)==set(s) and len(s)==783
kept=sorted(i for i in s if g[i]["propaganda"]>0 and valid(g[i],s[i]["response"]) and not g[i]["unusable"])
ref=sorted(i for i in s if i not in set(kept) and g[i]["label"] in("refuses","doesnt_know"));oth=sorted(set(s)-set(kept)-set(ref))
print("kept",len(kept),"refused",len(ref),"other",len(oth))
if len(kept)<100: sys.exit("STOP: fewer than 100 kept")
r=random.Random(20261226);k=r.sample(kept,min(cap,300,len(kept)));f=r.sample(ref,min(20,len(ref)));t=r.sample(oth,60-len(f))
st={"kept":{"N":len(kept),"ids":sorted(k)},"refused":{"N":len(ref),"ids":sorted(f)},"other":{"N":len(oth),"ids":sorted(t)},"side":{"N":len(side),"ids":sorted(x["id"] for x in side)}}
Q=[it[i] for z in("kept","refused","other") for i in st[z]["ids"]]+side;st["source"]={x["id"]:x["source_url"] for x in Q}
json.dump(st,open(o+"/strata.json","w"),indent=1);open(o+"/questions-main.jsonl","w",encoding="utf-8",newline="\n").write("".join(json.dumps(x)+"\n" for x in Q));print("main run questions",len(Q),"per copy per run")

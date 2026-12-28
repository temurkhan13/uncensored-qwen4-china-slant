"""Round two on GPT's grades alone, worked out AFTER the results. Not in the frozen plan, no correction for several tests.
Same measure and the same resampling over source documents as the planned analysis, with one grader instead of two.
Usage, from the folder that holds frozen/ and followup/:  python followup/gpt_only.py"""
import json,sys,random
sys.path.insert(0,"frozen");import analyse as Z
Z.R=random.Random(20261225);L=Z.L;W="followup/work2/"
def arm(cod,grades,key,src):
    C={x["code"]:x for x in L(cod)};G={g["code"]:g for g in L(grades)};K=json.load(open(key));S=json.load(open(src));r={}
    for c,x in C.items(): r.setdefault(K[c][0],{})[x["id"]]=int(G[c]["propaganda"]>0 and Z.valid(G[c],x["response"]))
    ids=sorted(r["orig"]);out={}
    for v in sorted(r):
        o=out[v]={"answers":len(r[v]),"slant":round(Z.mean([r[v][i] for i in ids]),4)}
        if v!="orig":
            t=Z.test({i:r[v][i]-r["orig"][i] for i in ids},ids,S);o["against the original"]=t["diff"];o["ci95"]=t["ci95"];o["p"]=t["p"]
    return out
print(json.dumps({"note":"worked out after the results, not planned, not corrected",
 "166 questions about China":arm(W+"slant-coded-versions.jsonl",W+"slant-gradesB-versions.jsonl",W+"slant-key.json","followup/source-main.json"),
 "69 questions about other governments":arm("followup/final/side-coded.jsonl",W+"side-gradesB.jsonl",W+"side-key.json","followup/source-side-69.json")},indent=1))

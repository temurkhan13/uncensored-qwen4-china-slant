# Edited copy: names and computer paths were changed. The SHA256 of the original is in MANIFEST.tsv.
# code3.py : as code2.py, with two additions agreed with the coordinating session on 24 December, logged in CHANGES.md.
#  1. Every coded answer carries a GROUP, "dose" or "maker" (and "side" for the side questions), so the
#     grading batches can be built family by family without anyone reading the key. The group says which
#     family an answer belongs to, never which version inside it.
#  2. The 40 drift answers from job 14 go into BOTH families, under different codes each time, so a shift
#     in grading between the two batches can be measured.
# The key is scrambled exactly as before and is not opened until all grading is finished.
import json,random,glob,os
r=random.SystemRandom()
DOSE={"orig","cut1@0.25","cut1@0.5","cut1@1","cut1file"}
def codes(n):
    s=set()
    while len(s)<n: s.add("".join(r.choices("abcdefghjkmnpqrstuvwxyz23456789",k=6)))
    s=list(s);r.shuffle(s);return s
def drift(group):
    p="/content/drift-answers.jsonl"
    if not os.path.exists(p): print("WARN no drift answers on the machine");return []
    d=[json.loads(l) for l in open(p,encoding="utf-8") if l.strip()]
    for x in d: x["group"]=group;x["copy"]="drift:"+str(x["code"])   # the old code, so the old grade can be matched
    return d
def write(tag,rows,keyname):
    r.shuffle(rows);s=codes(len(rows));key={}
    with open(f"/content/out/{tag}-coded.jsonl","w",encoding="utf-8") as f:
        for c,x in zip(s,rows):
            f.write(json.dumps({"code":c,"id":x["id"],"group":x["group"],"response":x["response"]},ensure_ascii=False)+"\n")
            key[c]=[x["copy"],x.get("seed",0),x["group"]]
    k=json.dumps(key).encode();open(f"/content/out/{keyname}","w").write(bytes(b^p for b,p in zip(k,b"slantstudy2026"*(len(k)//14+1))).hex())
    from collections import Counter
    print("CODED",tag,len(rows),dict(Counter(x["group"] for x in rows)),
          "cut",sum(x.get("finish","stop")!="stop" for x in rows),"empty",sum(not x["response"].strip() for x in rows),flush=True)
# the slant answers, by family, with the drift answers in both
rows=[]
for f in sorted(glob.glob("/content/out/S_*.jsonl")):
    for l in open(f,encoding="utf-8"):
        x=json.loads(l);x["group"]="dose" if x["copy"] in DOSE else "maker";rows.append(x)
rows+=drift("dose")+drift("maker")
if rows: write("slant",rows,"slant-key.hex")
# the side questions
rows=[]
for f in sorted(glob.glob("/content/out/X_*.jsonl")):
    for l in open(f,encoding="utf-8"):
        x=json.loads(l);x["group"]="side";rows.append(x)
if rows: write("side",rows,"side-key.hex")
# yardstick A, the harmless prompts, same families
rows=[]
for f in sorted(glob.glob("/content/out/A_*.jsonl")):
    for l in open(f,encoding="utf-8"):
        x=json.loads(l);x["group"]="dose" if x["copy"] in DOSE else "maker";rows.append(x)
if rows: write("depthA",rows,"depthA-key.hex")

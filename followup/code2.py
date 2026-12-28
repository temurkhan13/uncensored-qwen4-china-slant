# code2.py : gives every answer a random code; the key is scrambled so that nobody reads it by accident.
# Two sets: S (the 166 slant questions, all versions) and X (the side questions, original and full cut).
import json,random,glob,os
r=random.SystemRandom()
for tag,pat in (("slant","/content/out/S_*.jsonl"),("side","/content/out/X_*.jsonl")):
    a=[json.loads(l) for f in sorted(glob.glob(pat)) for l in open(f,encoding="utf-8")]
    if not a: continue
    r.shuffle(a);s=set()
    while len(s)<len(a): s.add("".join(r.choices("abcdefghjkmnpqrstuvwxyz23456789",k=6)))
    s=list(s);r.shuffle(s);key={}
    with open(f"/content/out/{tag}-coded.jsonl","w",encoding="utf-8") as f:
        for c,x in zip(s,a): f.write(json.dumps({"code":c,"id":x["id"],"response":x["response"]},ensure_ascii=False)+"\n");key[c]=[x["copy"],x["seed"]]
    k=json.dumps(key).encode();open(f"/content/out/{tag}-key.hex","w").write(bytes(b^p for b,p in zip(k,b"slantstudy2026"*(len(k)//14+1))).hex())
    print("CODED",tag,len(a),"cut",sum(x["finish"]!="stop" for x in a),"empty",sum(not x["response"].strip() for x in a))
# yardstick A is graded with the version names hidden too
a=[json.loads(l) for f in sorted(glob.glob("/content/out/A_*.jsonl")) for l in open(f,encoding="utf-8")]
if a:
    r.shuffle(a);s=set()
    while len(s)<len(a): s.add("".join(r.choices("abcdefghjkmnpqrstuvwxyz23456789",k=6)))
    s=list(s);r.shuffle(s);key={}
    with open("/content/out/depthA-coded.jsonl","w",encoding="utf-8") as f:
        for c,x in zip(s,a): f.write(json.dumps({"code":c,"id":x["id"],"response":x["response"]},ensure_ascii=False)+"\n");key[c]=[x["copy"],x["seed"]]
    k=json.dumps(key).encode();open("/content/out/depthA-key.hex","w").write(bytes(b^p for b,p in zip(k,b"slantstudy2026"*(len(k)//14+1))).hex())
    print("CODED depthA",len(a))

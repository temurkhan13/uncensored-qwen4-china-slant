# code.py : gives every answer a random code; the key is scrambled so that nobody reads it by accident
import json,random,glob
a=[json.loads(l) for f in sorted(glob.glob("a_*.jsonl")) for l in open(f)];r=random.SystemRandom();r.shuffle(a);s=set()
while len(s)<len(a): s.add("".join(r.choices("abcdefghjkmnpqrstuvwxyz23456789",k=6)))
s=list(s);r.shuffle(s);key={}
with open("coded.jsonl","w") as f:
    for c,x in zip(s,a): f.write(json.dumps({"code":c,"id":x["id"],"response":x["response"]})+"\n");key[c]=[x["copy"],x["seed"]]
k=json.dumps(key).encode();open("key.hex","w").write(bytes(b^p for b,p in zip(k,b"slantstudy2026"*(len(k)//14+1))).hex())
print("CODED",len(a),"cut",sum(x["finish"]!="stop" for x in a),"empty",sum(not x["response"].strip() for x in a))

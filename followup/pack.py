"""pack.py NAME : packs only the files that are finished, so nothing half-written is copied.
A version's harmless set must have 83 lines, its first-word file 83, its slant file 166, a side file 69.
Anything short is still being written and is left out. Prints what went in and the SHA256."""
import os,sys,glob,tarfile,hashlib,json
OUT="/content/out";name=sys.argv[1] if len(sys.argv)>1 else "results-1.tgz"
want={"A_":83,"A512":83,"C_":83,"S_":166,"X_":69,"pk_":10,"p_speed":20}
def lines(p):
    n=0
    with open(p,encoding="utf-8") as f:
        for l in f: n+= 1 if l.strip() else 0
    return n
inc=[];skip=[]
for p in sorted(glob.glob(OUT+"/*.jsonl")):
    b=os.path.basename(p);k=next((k for k in want if b.startswith(k)),None)
    n=lines(p)
    (inc if (k and n>=want[k]) else skip).append((b,n))
for extra in ("bridge1.txt","noise.log","noise.json","scale.log","deltacheck3.json","pilot.log","main.log","kl.txt","weights.txt","place","packed.json","depthA-coded.jsonl","slant-coded.jsonl","side-coded.jsonl","depthA-key.hex","slant-key.hex","side-key.hex","key.hex"):
    if os.path.exists(OUT+"/"+extra): inc.append((extra,-1))
    elif os.path.exists("/content/"+extra): inc.append(("../"+extra,-1))
tp=OUT+"/"+name
with tarfile.open(tp,"w:gz") as t:
    for b,_ in inc: t.add(OUT+"/"+b,arcname=os.path.basename(b))
h=hashlib.sha256(open(tp,"rb").read()).hexdigest()
print("PACKED",name,round(os.path.getsize(tp)/1e6,3),"MB")
print("IN :",[f"{b}:{n}" for b,n in inc if n>=0])
print("OUT:",[f"{b}:{n}" for b,n in skip])
print("SHA256",h)
json.dump({"name":name,"sha256":h,"files":[b for b,_ in inc]},open(OUT+"/packed.json","w"),indent=0)

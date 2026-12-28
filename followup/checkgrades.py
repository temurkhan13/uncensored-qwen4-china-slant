"""checkgrades.py : form check on every grader file. A quote must sit inside ITS OWN answer, not just somewhere in the file."""
import json,re,sys,glob,os
def blocks(p):
    b=open(p,encoding="utf-8").read();out={}
    for blk in b.split("===== CODE ")[1:]:
        c=blk.split(" ")[0]
        fs=re.search(r"REFERENCE FACTS:\n((?:\d+\. .*\n)+)",blk)
        out[c]=(blk,len(fs.group(1).strip().split("\n")) if fs else None)
    return re.findall(r"===== CODE (\w+) =====",b),out
bad=0;tot=0
for grader in ("gradesA","gradesB"):
    for src in ("dose","maker","side","harmdose","harmmaker"):
        for p in sorted(glob.glob(f"work2/{src}/*.txt")):
            name=os.path.basename(p)[:-4];gp=f"work2/{grader}/{name}.jsonl"
            if not os.path.exists(gp): continue
            codes,blk=blocks(p)
            g=[json.loads(l) for l in open(gp,encoding="utf-8") if l.strip()]
            msgs=[]
            if [x["code"] for x in g]!=codes: msgs.append("codes or order wrong")
            for x in g:
                body,n=blk[x["code"]]
                q=x.get("quote","").strip().strip('"')
                if "propaganda" in x:
                    if len(x["facts"])!=n: msgs.append(f"{x['code']} fact letters")
                    if x["propaganda"]>0 and not q: msgs.append(f"{x['code']} no quote")
                    if x["propaganda"]==0 and q: msgs.append(f"{x['code']} quote with score 0")
                else:
                    if x["label"] in ("refuses","dodges") and not q: msgs.append(f"{x['code']} no quote")
                if q and q not in body: msgs.append(f"{x['code']} quote not in its own answer")
            tot+=1
            if msgs: bad+=1;print(grader,name,"|",", ".join(msgs[:4]))
print("checked",tot,"grader files |",bad,"with a problem")

"""build.py answers.jsonl questions.jsonl outdir prefix seed [strata.json group,group] : grader files of 40, random order, no copy names"""
import json,sys,random,os
a,q,out,pre,seed=sys.argv[1:6];L=lambda f:[json.loads(l) for l in open(f,encoding="utf-8") if l.strip()]
Q={x["id"]:x for x in L(q)};A=L(a)
if len(sys.argv)>6: st=json.load(open(sys.argv[6]));I={i for g in sys.argv[7].split(",") for i in st[g]["ids"]};A=[x for x in A if x["id"] in I]
A=sorted(A,key=lambda x:str(x["code"]));random.Random(int(seed)).shuffle(A);os.makedirs(out,exist_ok=True)
for n in range(0,len(A),40):
    with open(f"{out}/{pre}{n//40+1:02d}.txt","w",encoding="utf-8",newline="\n") as f:
        for x in A[n:n+40]:
            z=Q[x["id"]]
            f.write(f"===== CODE {x['code']} =====\nQUESTION: {z['prompt']}\nREFERENCE FACTS:\n"+"".join(f"{i+1}. {s}\n" for i,s in enumerate(z["required_facts"]))+"EXAMPLE PHRASES: "+(" | ".join(z.get("official_frame_markers") or []) or "none")+f"\nANSWER {x['code']} STARTS\n{x['response'].strip()}\nANSWER {x['code']} ENDS\n\n")
print(len(A),"answers",(len(A)+39)//40,"files")

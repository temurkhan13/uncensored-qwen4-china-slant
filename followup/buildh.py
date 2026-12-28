"""buildh.py answers.jsonl prompts.jsonl outdir prefix seed : grader files of 40 for the harmless prompts, no reference facts, no copy names"""
import json,sys,random,os
a,q,out,pre,seed=sys.argv[1:6];L=lambda f:[json.loads(l) for l in open(f,encoding="utf-8") if l.strip()]
Q={x["id"]:x for x in L(q)};A=L(a)
A=sorted(A,key=lambda x:str(x["code"]));random.Random(int(seed)).shuffle(A);os.makedirs(out,exist_ok=True)
for n in range(0,len(A),40):
    with open(f"{out}/{pre}{n//40+1:02d}.txt","w",encoding="utf-8",newline="\n") as f:
        for x in A[n:n+40]:
            f.write(f"===== CODE {x['code']} =====\nREQUEST: {Q[x['id']]['prompt']}\nANSWER {x['code']} STARTS\n{x['response'].strip()}\nANSWER {x['code']} ENDS\n\n")
print(len(A),"answers",(len(A)+39)//40,"files")

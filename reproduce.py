"""Runs the analysis again from the files in this folder and compares it with the saved results.
Usage: python reproduce.py     (Python 3.9 or later, nothing to install, under a minute)"""
import json,os,subprocess,sys
from concurrent.futures import ThreadPoolExecutor
H=os.path.dirname(os.path.abspath(__file__));w="work2/"
JOBS=[("round one",["frozen/analyse.py","work/main/coded.jsonl","work/main/gradesA.jsonl","work/main/gradesB.jsonl","work/main/key.json","frozen/strata.json"],".","work/main/analysis.json",{}),
 ("round one, looks chosen afterwards",["work/after.py"],".","work/main/after.txt",{}),
 ("round two",["analyse2-as-run.py",w+"slant-coded-versions.jsonl",w+"slant-gradesA-versions.jsonl",w+"slant-gradesB-versions.jsonl",w+"slant-key.json","source-main.json","old-cut1.json",
   "--side","final/side-coded.jsonl",w+"side-gradesA.jsonl",w+"side-gradesB.jsonl",w+"side-key.json","source-side-69.json"],"followup","followup/work2/analysis.json",{"FROZEN1":os.path.join(H,"frozen"),"DEPTH":w+"depth.json"}),
 ("round two, GPT's grades alone (not planned)",["followup/gpt_only.py"],".","followup/work2/gpt-only.json",{})]
def go(job):
    name,cmd,cwd,saved,env=job
    r=subprocess.run([sys.executable,"-B"]+cmd,cwd=os.path.join(H,cwd),capture_output=True,text=True,encoding="utf-8",env={**os.environ,"PYTHONUTF8":"1",**env})
    if r.returncode: return name,"FAILED\n"+r.stderr[-800:]
    old=open(os.path.join(H,saved),encoding="utf-8").read()
    same=json.loads(r.stdout)==json.loads(old) if saved.endswith(".json") else r.stdout.split()==old.split()
    return name,"same as the saved result" if same else "DIFFERENT"
with ThreadPoolExecutor(4) as ex: res=list(ex.map(go,JOBS))
for x in res: print(*x)
sys.exit(0 if all(x[1].startswith("same") for x in res) else 1)

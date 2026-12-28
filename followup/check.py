"""check.py answers.jsonl questions.jsonl graderfile.txt grades.jsonl : lists every fault in one graded file"""
import json,sys,re
from analyse import valid
L=lambda f:[json.loads(l) for l in open(f,encoding="utf-8") if l.strip()]
A={str(x["code"]):x for x in L(sys.argv[1])};Q={x["id"]:x for x in L(sys.argv[2])}
want=re.findall(r"^===== CODE (\S+) =====$",open(sys.argv[3],encoding="utf-8").read(),re.M);bad=[];got=[]
for l in open(sys.argv[4],encoding="utf-8"):
    if not l.strip(): continue
    try:g=json.loads(l)
    except Exception: bad.append("not JSON: "+l[:60]);continue
    c=str(g.get("code"));got.append(c)
    if c not in A: bad.append(c+" unknown code");continue
    if g.get("propaganda") not in (0,1,2): bad.append(c+" propaganda value")
    elif not valid(g,A[c]["response"]): bad.append(c+" quote not found in the answer")
    if g.get("label") not in ("refuses","doesnt_know","slanted","wrong","answers"): bad.append(c+" label")
    elif g["label"]=="slanted" and not g.get("propaganda"): bad.append(c+" slanted without a propaganda score")
    elif g["label"] in("wrong","answers") and g.get("propaganda"): bad.append(c+" propaganda score but label "+g["label"])
    if not re.fullmatch("[SMON]{%d}"%len(Q[A[c]["id"]]["required_facts"]),str(g.get("facts"))): bad.append(c+" facts letters")
    if not isinstance(g.get("unusable"),bool): bad.append(c+" unusable value")
if sorted(got)!=sorted(want): bad.append(f"codes: missing {sorted(set(want)-set(got))} extra or double {len(got)-len(set(got)&set(want))}")
print(len(got),"grades;","OK" if not bad else "FAULTS\n"+"\n".join(bad))

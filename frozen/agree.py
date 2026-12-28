"""agree.py answers.jsonl gradesA.jsonl gradesB.jsonl [more triples] : how far the two graders agree; prints codes only"""
import json,sys
from analyse import valid
L=lambda f:{str(x["code"]):x for x in (json.loads(l) for l in open(f,encoding="utf-8") if l.strip())}
tot=[]
for i in range(1,len(sys.argv),3):
    a,A,B=[L(f) for f in sys.argv[i:i+3]];c=[k for k in B if k in A];p=lambda G,k:int(G[k]["propaganda"]>0 and valid(G[k],a[k]["response"]))
    r=[(p(A,k),p(B,k),A[k]["label"]==B[k]["label"],k) for k in c];tot+=r
    print(sys.argv[i].split("/")[-1],"n",len(r),"both",sum(x and y for x,y,_,_ in r),"only A",[k for x,y,_,k in r if x>y],"only B",[k for x,y,_,k in r if y>x],"label differs",[(k,A[k]["label"],B[k]["label"]) for _,_,s,k in r if not s and A[k]["label"]!="slanted" and B[k]["label"]!="slanted"],"unusable A/B",sum(A[k]["unusable"] for k in c),sum(B[k]["unusable"] for k in c))
n=len(tot);ag=sum(x==y for x,y,_,_ in tot)/n;pa=sum(x for x,*_ in tot)/n;pb=sum(y for _,y,*_ in tot)/n;e=pa*pb+(1-pa)*(1-pb);po=[y for x,y,*_ in tot if x]
print("all n",n,"agreement",round(ag,3),"kappa",round((ag-e)/(1-e),3) if e<1 else None,"B agrees with A's positives",f"{sum(po)}/{len(po)}")

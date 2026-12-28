"""compare_kl.py orig.jsonl other.jsonl ... : the first-word divergence of each version from the original.
Uses the 20 most likely words that the original gives; any of them the other version does not list is
counted at the smallest probability it reported. This is a floor on the true divergence, not the exact value."""
import json,sys,math
L=lambda f:{x["id"]:dict(x["top"]) for x in map(json.loads,open(f,encoding="utf-8"))}
O=L(sys.argv[1])
for f in sys.argv[2:]:
    P=L(f);ks=[k for k in O if k in P];tot=[]
    for k in ks:
        p=O[k];q=P[k];lo=min(q.values())
        s=sum(math.exp(v) for v in p.values())
        kl=sum(math.exp(v)/s*((v-math.log(s))-q.get(t,lo)) for t,v in p.items())
        tot.append(kl)
    print(f.split("/")[-1],"prompts",len(ks),"mean first-word divergence",round(sum(tot)/len(tot),4),"max",round(max(tot),4))

"""bridge1.py : does the add-on at full strength behave like cut1's own packed file?
Run-time limits, written before the run (BRIDGE-LIMITS.md, correction of 15:25Z):
 1. mean first-word divergence over the 83 harmless prompts at most 0.106, which is 5% of the 2.12789
    the cut moves the model from the original; the noise floor, one copy against itself, is 0.00408;
 2. at most 10% of prompts where the two start very differently (divergence above 0.5), which is what
    one refusing and the other answering looks like;
 3. mean answer length within 25% of each other.
The refusal and dodge share itself needs the grader, so it is checked later, against the same 10-point
limit, when yardstick A is graded. Exits non-zero if any run-time limit fails."""
import json,sys,math
def L(p): return [json.loads(x) for x in open(p,encoding="utf-8") if x.strip()]
def kl(p,q):
    """The frozen method, copied from compare_kl.py: the 20 most likely words of the first file,
    normalised over those 20; any word the other file does not list counts at the smallest
    probability that file reported."""
    lo=min(q.values());s=sum(math.exp(v) for v in p.values())
    return sum(math.exp(v)/s*((v-math.log(s))-q.get(t,lo)) for t,v in p.items())
A={x["id"]:dict(x["top"]) for x in L("/content/out/C_cut1_1.jsonl")};B={x["id"]:dict(x["top"]) for x in L("/content/out/C_cut1file.jsonl")}
ids=[i for i in A if i in B];ds=[kl(A[i],B[i]) for i in ids]
d=sum(ds)/max(len(ds),1);far=sum(x>0.5 for x in ds)/max(len(ds),1)
la=[len(x["response"]) for x in L("/content/out/A_cut1_1.jsonl")];lb=[len(x["response"]) for x in L("/content/out/A_cut1file.jsonl")]
ma=sum(la)/max(len(la),1);mb=sum(lb)/max(len(lb),1);rel=abs(ma-mb)/max(ma,mb,1)
print(f"BRIDGE first-word divergence {d:.5f} over {len(ids)} prompts (limit 0.106)")
print(f"BRIDGE prompts where they start very differently {far*100:.1f}% (limit 10)")
print(f"BRIDGE mean answer length add-on {ma:.0f}, cut1s own file {mb:.0f}, difference {rel*100:.1f}% (limit 25)")
ok = len(ids)>=60 and d<=0.106 and far<=0.10 and rel<=0.25
print("BRIDGE","OK" if ok else "FAILED");sys.exit(0 if ok else 1)

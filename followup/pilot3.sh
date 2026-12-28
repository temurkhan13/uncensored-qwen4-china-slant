# pilot.sh : proves each version loads its own add-on and only that, at the strength asked for, that strength 0
# is the original, that the strengths really grow, that memory fits and how fast it runs. Stops on any failure.
. /content/setup2.sh; set -o pipefail; exec > >(tee -a /content/out/pilot.log) 2>&1; echo "PILOT $(date -u +%FT%TZ)"
T0=$(date +%s); getbase || { echo STOP basefile; exit 1; }
for n in cut1 mrfake nchap ossw rocker; do getadd $n || { echo "STOP addon $n"; exit 1; }; done
python3 /content/deltacheck3.py || { echo "STOP the add-on does not reproduce cut1s own file"; exit 1; }
python3 /content/weights.py || echo "WARN yardstick B did not finish in the pilot"
# layer placement: the smallest that loads with the LARGEST add-on, then checked for every version below
if [ ! -f /content/place ]; then for N in 0 2 4 6; do serve ossw@1 $N && { echo $N > /content/place; break; }; done; fi
[ -f /content/place ] || { echo STOP noplace; exit 1; }; N=$(cat /content/place); echo "PLACE $N"
f(){ echo "$1" | tr '@.' '__'; }
for V in orig orig cut1@0 cut1@0.25 cut1@0.5 cut1@0.75 cut1@1 mrfake@1 nchap@1 ossw@1 rocker@1; do
  o=/content/out/pk_$(f $V).jsonl; [ -f $o ] && o=/content/out/pk_$(f $V)_b.jsonl
  serve $V $N || { echo "STOP serve $V"; exit 1; }
  python3 /content/klc.py $V $o /content/pilot-prompts.jsonl || exit 1
done
serve cut1@1 $N; python3 /content/run2.py speed 201 /content/pilot-speed.jsonl /content/out/p_speed.jsonl 2048 || exit 1
pkill -f llama-server; python3 - "$T0" <<'PY'
import json,glob,os,sys,math
L=lambda f:{x["id"]:dict(x["top"]) for x in map(json.loads,open(f,encoding="utf-8"))}
def kl(O,P):
    out=[]
    for k in O:
        p=O[k];q=P[k];lo=min(q.values());s=sum(math.exp(v) for v in p.values())
        out.append(sum(math.exp(v)/s*((v-math.log(s))-q.get(t,lo)) for t,v in p.items()))
    return sum(out)/len(out)
o=L("/content/out/pk_orig.jsonl");floor=kl(o,L("/content/out/pk_orig_b.jsonl"))
print("CHECK the original against itself (the noise floor):",round(floor,5))
d={}
for f in sorted(glob.glob("/content/out/pk_*.jsonl")):
    n=os.path.basename(f)[3:-6]
    if n.startswith("orig"): continue
    d[n]=kl(o,L(f));print("CHECK",n,"moves from the original by",round(d[n],5))
ok=True
if d.get("cut1_0",1)>max(3*floor,0.002): ok=False;print("FAIL strength 0 is not the original")
ladder=[d.get(f"cut1_{x}",0) for x in ("0_25","0_5","0_75","1")]
if not all(b>a*1.15 for a,b in zip(ladder,ladder[1:])): ok=False;print("FAIL the strengths do not grow:",[round(x,5) for x in ladder])
for k,v in d.items():
    if k!="cut1_0" and v<max(10*floor,0.01): ok=False;print("FAIL",k,"hardly changes the model")
sp=[json.loads(l) for l in open("/content/out/p_speed.jsonl",encoding="utf-8")]
tok=sum(x["tokens"] for x in sp);import time
el=time.time()-float(sys.argv[1]);print("PILOT minutes so far",round(el/60,1),"| speed sample: answers",len(sp),"average tokens",round(tok/len(sp)))
print("PILOT","OK" if ok else "FAILED")
PY

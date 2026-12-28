"""weights2.py : yardstick B, how big each version's change to the weights is.
Cheap version: the original's parts are dequantised ONCE (all 52 small parts, and 4 of the 26 fused
expert parts, which are sampled because dequantising all of them takes about an hour of machine time).
Each version's change comes from its own add-on, so no version needs a second pass over the base.
Reported as the size of the change over the size of the weights, for the parts each add-on touches."""
import json,sys,numpy as np
from gguf import GGUFReader
from gguf.quants import dequantize
B=GGUFReader("/content/m/Qwen4-35B-A3B-Q4_K_M.gguf");TB={t.name:t for t in B.tensors}
ADD={}
for v in ("cut1","mrfake","nchap","ossw","rocker"):
    try: ADD[v]={t.name:t for t in GGUFReader(f"/content/a/{v}.gguf").tensors}
    except Exception as e: print("could not read",v,e)
names=sorted({n[:-7] for A in ADD.values() for n in A if n.endswith(".lora_a")})
small=[n for n in names if "exps" not in n];big=[n for n in names if "exps" in n]
sample=big[::max(1,len(big)//4)][:4]
W={}
for n in small+sample:
    if n in TB: W[n]=dequantize(TB[n].data,TB[n].tensor_type).astype(np.float32)
print("base parts dequantised:",len(W),flush=True)
def prod(a,b,rk):
    a=np.array(a,dtype=np.float32);b=np.array(b,dtype=np.float32)
    a=a if a.shape[0]==rk else a.T;b=b if b.shape[1]==rk else b.T;return b@a
out={}
for v,A in ADD.items():
    num=0.0;den=0.0;parts=0;worst=("",0.0);rk=None
    for n,w in W.items():
        if n+".lora_a" not in A: continue
        a=np.array(A[n+".lora_a"].data,dtype=np.float32);b=np.array(A[n+".lora_b"].data,dtype=np.float32)
        r=min(a.shape[-2:]) if a.ndim==2 else min(a.shape[1:])
        if a.ndim==2:
            P=prod(a,b,r)
            if P.shape!=w.shape: P=P.T
            d=float(np.square(P).sum());e=float(np.square(w).sum())
        else:
            ne=a.shape[0];es=list(range(0,ne,max(1,ne//3)))[:3];d=e=0.0
            for x in es:
                P=prod(a[x],b[x],r);ww=w[x] if w.ndim==3 else w
                if P.shape!=ww.shape: P=P.T
                d+=float(np.square(P).sum());e+=float(np.square(ww).sum())
            d*=ne/len(es);e*=ne/len(es)
        num+=d;den+=e;parts+=1
        rr=(d/e)**.5
        if rr>worst[1]: worst=(n,rr)
    out[v]={"parts measured":parts,"rank":r,"size of the change over the size of the weights":round((num/den)**.5,6) if den else None,
            "largest part":[worst[0],round(worst[1],5)],
            "at each strength":{s:round(s*(num/den)**.5,6) for s in (0.25,0.5,0.75,1.0)} if v=="cut1" and den else None}
    print(v,json.dumps(out[v]),flush=True)
json.dump(out,open("/content/out/weights.json","w"),indent=1)
print("WEIGHTS OK")

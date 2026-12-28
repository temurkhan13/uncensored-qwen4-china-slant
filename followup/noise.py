"""noise.py : is the gap on the expert parts the packing noise, or a wrong add-on?
If the add-on is right, then for EVERY part the leftover (real change minus the add-on's change) is
just the noise from packing the edited weights back into 4 bits, so leftover divided by the size of
the weights should come out about the same number everywhere. The small parts, which pass their limit
at 0.98 overlap, set that number; the four expert parts are then compared against it.
A wrong add-on on the expert parts would leave a much larger leftover than the small parts show."""
import json,sys,numpy as np
from gguf import GGUFReader
from gguf.quants import dequantize
O=GGUFReader("/content/m/Qwen4-35B-A3B-Q4_K_M.gguf");C=GGUFReader("/content/m1/OpenUncensored_Qwen4-35B-A3B-Uncensored-Q4_K_M.gguf")
TO={t.name:t for t in O.tensors};TC={t.name:t for t in C.tensors};A={t.name:t for t in GGUFReader("/content/a/cut1.gguf").tensors}
def prod(a,b,rk=2):
    a=np.array(a,dtype=np.float32);b=np.array(b,dtype=np.float32)
    a=a if a.shape[0]==rk else a.T;b=b if b.shape[1]==rk else b.T;return b@a
names=sorted({n[:-7] for n in A if n.endswith(".lora_a")})
small=[n for n in names if "exps" not in n][:8];big=[n for n in names if "exps" in n]
sample=big[::max(1,len(big)//4)][:4]
rows=[]
for n in small+sample:
    W0=dequantize(TO[n].data,TO[n].tensor_type).astype(np.float32);W1=dequantize(TC[n].data,TC[n].tensor_type).astype(np.float32)
    D=W1-W0;a=np.array(A[n+".lora_a"].data,dtype=np.float32);b=np.array(A[n+".lora_b"].data,dtype=np.float32)
    if a.ndim==2:
        P=prod(a,b)
        if P.shape!=D.shape: P=P.T
        kind="small";lo=float(np.linalg.norm(D-P));w=float(np.linalg.norm(W0));ch=float(np.linalg.norm(P))
    else:
        kind="experts";ne=a.shape[0];es=list(range(0,ne,max(1,ne//3)))[:3];lo=w=ch=0.0
        for e in es:
            P=prod(a[e],b[e]);d3=D[e];w0=W0[e]
            if P.shape!=d3.shape: P=P.T
            lo+=float(np.square(d3-P).sum());w+=float(np.square(w0).sum());ch+=float(np.square(P).sum())
        lo,w,ch=lo**.5,w**.5,ch**.5
    rows.append([n,kind,round(lo/w,5),round(ch/w,5)])
    print(rows[-1],flush=True)
sm=[r[2] for r in rows if r[1]=="small"];ex=[r[2] for r in rows if r[1]=="experts"]
print("leftover over size of weights: small parts",[round(x,5) for x in sm])
print("                               expert parts",[round(x,5) for x in ex])
print("mean small",round(float(np.mean(sm)),5),"| mean experts",round(float(np.mean(ex)),5),
      "| ratio",round(float(np.mean(ex))/max(float(np.mean(sm)),1e-9),2))
print("size of the add-ons change over the size of the weights: small",[round(r[3],5) for r in rows if r[1]=='small'],
      "experts",[round(r[3],5) for r in rows if r[1]=='experts'])
json.dump(rows,open("/content/out/noise.json","w"),indent=0);print("NOISE DONE")

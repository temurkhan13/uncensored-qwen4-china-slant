"""scale.py : is the add-on's change on the expert parts simply too small by a constant factor?
For each part, find the single number k that best fits the real change: k = <D,P>/|P|^2. If the add-on
is right and the leftover is noise, k is about 1. A constant k of 2 (or 1.5) on the expert parts and 1
on the small parts means the converter lost a factor there, and the add-on would apply too little
change to the experts. Also prints how each tensor is packed, since coarser packing means more noise."""
import json,numpy as np
from gguf import GGUFReader
from gguf.quants import dequantize
O=GGUFReader("/content/m/Qwen4-35B-A3B-Q4_K_M.gguf");C=GGUFReader("/content/m1/OpenUncensored_Qwen4-35B-A3B-Uncensored-Q4_K_M.gguf")
TO={t.name:t for t in O.tensors};TC={t.name:t for t in C.tensors};A={t.name:t for t in GGUFReader("/content/a/cut1.gguf").tensors}
def prod(a,b,rk=2):
    a=np.array(a,dtype=np.float32);b=np.array(b,dtype=np.float32)
    a=a if a.shape[0]==rk else a.T;b=b if b.shape[1]==rk else b.T;return b@a
names=sorted({n[:-7] for n in A if n.endswith(".lora_a")})
small=[n for n in names if "exps" not in n][:6];big=[n for n in names if "exps" in n]
for n in small+big[::max(1,len(big)//4)][:4]:
    W0=dequantize(TO[n].data,TO[n].tensor_type).astype(np.float32);W1=dequantize(TC[n].data,TC[n].tensor_type).astype(np.float32)
    D=W1-W0;a=np.array(A[n+".lora_a"].data,dtype=np.float32);b=np.array(A[n+".lora_b"].data,dtype=np.float32)
    ty=str(TO[n].tensor_type).split(".")[-1]
    if a.ndim==2:
        P=prod(a,b)
        if P.shape!=D.shape: P=P.T
        k=float((D*P).sum()/np.square(P).sum());left=float(np.linalg.norm(D-k*P)/np.linalg.norm(D))
        print([n,ty,"best factor",round(k,4),"leftover after it",round(left,4)],flush=True)
    else:
        ks=[];ls=[];ne=a.shape[0]
        for e in list(range(0,ne,max(1,ne//3)))[:3]:
            P=prod(a[e],b[e]);d3=D[e]
            if P.shape!=d3.shape: P=P.T
            k=float((d3*P).sum()/np.square(P).sum());ks.append(round(k,4));ls.append(round(float(np.linalg.norm(d3-k*P)/np.linalg.norm(d3)),4))
        print([n,ty,"best factor per expert",ks,"leftover after it",ls],flush=True)
print("SCALE DONE")

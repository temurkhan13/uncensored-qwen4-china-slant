"""deltacheck2.py : the add-on against the real change in cut1's own packed file.
This replaces the check against the maker's PEFT adapter, which compares two different storage
conventions and cannot be read reliably (see CHANGES.md, 24 December). Here the question is the one
that matters: does loading this add-on over the original make the same change to the weights that
cut1's own file has? Quantisation noise is large, so the measure is the overlap of directions.
Covers every small part (52 of 78) and a sample of the fused expert parts.
Passes only if every part checked has overlap at least 0.90 and a size within 15% of the real change."""
import json,sys,numpy as np
from gguf import GGUFReader
from gguf.quants import dequantize
O=GGUFReader("/content/m/Qwen4-35B-A3B-Q4_K_M.gguf");C=GGUFReader("/content/m1/OpenUncensored_Qwen4-35B-A3B-Uncensored-Q4_K_M.gguf")
TO={t.name:t for t in O.tensors};TC={t.name:t for t in C.tensors};A={t.name:t for t in GGUFReader("/content/a/cut1.gguf").tensors}
def prod(a,b,rk=2):
    a=np.array(a,dtype=np.float32);b=np.array(b,dtype=np.float32)
    a=a if a.shape[0]==rk else a.T; b=b if b.shape[1]==rk else b.T; return b@a
def cosine(x,y):
    x=x.ravel();y=y.ravel();d=np.linalg.norm(x)*np.linalg.norm(y);return float(x@y/d) if d else 0.0
names=sorted({n[:-7] for n in A if n.endswith(".lora_a")})
small=[n for n in names if "exps" not in n];big=[n for n in names if "exps" in n]
sample=big[::max(1,len(big)//4)][:4]
bad=[];rows=[];
for n in small+sample:
    if n not in TO or n not in TC: bad.append((n,"not in the packed files"));continue
    W0=dequantize(TO[n].data,TO[n].tensor_type).astype(np.float32);W1=dequantize(TC[n].data,TC[n].tensor_type).astype(np.float32)
    D=W1-W0
    a=np.array(A[n+".lora_a"].data,dtype=np.float32);b=np.array(A[n+".lora_b"].data,dtype=np.float32)
    if a.ndim==2:
        P=prod(a,b)
        if P.shape!=D.shape: P=P.T
        c=cosine(D,P);rt=float(np.linalg.norm(P)/max(np.linalg.norm(D),1e-9))
    else:                                   # fused experts: a few experts of this part
        cs=[];rs=[];ne=a.shape[0]
        for e in list(range(0,ne,max(1,ne//3)))[:3]:
            P=prod(a[e],b[e]);d3=D[e] if D.ndim==3 else D
            if P.shape!=d3.shape: P=P.T
            cs.append(cosine(d3,P));rs.append(float(np.linalg.norm(P)/max(np.linalg.norm(d3),1e-9)))
        c=min(cs);rt=float(np.mean(rs))
    rows.append([n,round(c,4),round(rt,4)])
    if c<0.90 or not (0.85<rt<1.15): bad.append((n,f"overlap {c:.3f}, size ratio {rt:.3f}"))
    print(rows[-1],flush=True)
json.dump(rows,open("/content/out/deltacheck2.json","w"),indent=0)
print("CHECKED",len(rows),"parts of 78 |",len(small),"small, ",len(sample),"sampled expert parts")
print("worst overlap",round(min(r[1] for r in rows),4) if rows else None,"| problems",len(bad),bad[:5])
ok = len(rows)>=52 and not bad
print("PARTS","OK" if ok else "FAILED");sys.exit(0 if ok else 1)

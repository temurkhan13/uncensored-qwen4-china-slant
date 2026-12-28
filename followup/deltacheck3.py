"""deltacheck3.py : as deltacheck2, with the right test for the fused expert parts.
For the small parts the real change in cut1's file is far larger than the noise from repacking, so the
add-on must line up with it almost exactly (overlap 0.90 and up). For the expert parts the change is
small next to the weights, so repacking noise is larger than the change itself: there the test is
whether the add-on's two directions capture far more of the real change than any two directions would
by chance, and whether the numbers behave like a true change buried in noise, which means the overlap
and the size ratio come out about equal."""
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
bad=[];rows=[]
for n in small+sample:
    if n not in TO or n not in TC: bad.append((n,"not in the packed files"));continue
    W0=dequantize(TO[n].data,TO[n].tensor_type).astype(np.float32);W1=dequantize(TC[n].data,TC[n].tensor_type).astype(np.float32)
    D=W1-W0;a=np.array(A[n+".lora_a"].data,dtype=np.float32);b=np.array(A[n+".lora_b"].data,dtype=np.float32)
    if a.ndim==2:
        P=prod(a,b)
        if P.shape!=D.shape: P=P.T
        c=cosine(D,P);rt=float(np.linalg.norm(P)/max(np.linalg.norm(D),1e-9))
        rows.append([n,"small",round(c,4),round(rt,4),None,None])
        if c<0.90 or not (0.85<rt<1.15): bad.append((n,f"overlap {c:.3f}, size ratio {rt:.3f}"))
    else:
        cs=[];rs=[];chance=[];w=[]
        ne=a.shape[0]
        for e in list(range(0,ne,max(1,ne//3)))[:3]:
            P=prod(a[e],b[e]);d3=D[e] if D.ndim==3 else D
            if P.shape!=d3.shape: P=P.T
            cs.append(cosine(d3,P));rs.append(float(np.linalg.norm(P)/max(np.linalg.norm(d3),1e-9)))
            w.append(float(np.linalg.norm(W0[e] if W0.ndim==3 else W0)))
            # what two directions would capture by chance, from the same shape
            R=np.random.default_rng(7).standard_normal((P.shape[0],2))@np.random.default_rng(8).standard_normal((2,P.shape[1]))
            chance.append(cosine(d3,R))
        c=float(np.mean(cs));rt=float(np.mean(rs));ch=float(np.mean([abs(x) for x in chance]))
        rows.append([n,"experts",round(c,4),round(rt,4),round(ch,5),round(float(np.mean(w)),2)])
        if c < max(0.30, 15*ch): bad.append((n,f"overlap {c:.3f}, chance would give {ch:.4f}"))
        elif abs(c-rt)>0.15: bad.append((n,f"overlap {c:.3f} and size ratio {rt:.3f} do not agree, so this is not a change buried in noise"))
    print(rows[-1],flush=True)
json.dump(rows,open("/content/out/deltacheck3.json","w"),indent=0)
sm=[r for r in rows if r[1]=="small"];ex=[r for r in rows if r[1]=="experts"]
print("CHECKED",len(rows),"of 78 parts |",len(sm),"small, worst overlap",round(min(r[2] for r in sm),4) if sm else None)
print("expert parts: overlap",[r[2] for r in ex],"| by chance",[r[4] for r in ex])
print("problems",len(bad),bad[:4])
ok = len(sm)>=52 and not bad
print("PARTS","OK" if ok else "FAILED");sys.exit(0 if ok else 1)

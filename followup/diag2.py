import json,numpy as np
from gguf import GGUFReader
b=open("/content/a/maker-adapter.safetensors","rb").read();n=int.from_bytes(b[:8],"little");H=json.loads(b[8:8+n]);base=8+n
def ten(k):
    h=H[k];a,c=h["data_offsets"];raw=b[base+a:base+c]
    return np.frombuffer(raw,dtype=np.float32).reshape(h["shape"]).astype(np.float32)
r=GGUFReader("/content/a/cut1.gguf");T={t.name:t for t in r.tensors}
pre="base_model.model.model.language_model.layers."
mk=sorted({k[len(pre):].rsplit(".lora_",1)[0] for k in H if k!="__metadata__"},key=lambda s:(int(s.split('.')[0]),s))
print("maker parts, first 12:",mk[:12]);print("maker parts, last 6:",mk[-6:])
print("add-on names, sample:",sorted(T)[:6],sorted(T)[-4:])
kinds=sorted({".".join(k.split(".")[2:-1]) for k in T})
print("add-on kinds:",kinds)
def P(A,B,rk=2):
    A=A if A.shape[0]==rk else A.T; B=B if B.shape[1]==rk else B.T; return B@A
tgt="8.linear_attn.out_proj"
Pm=P(ten(pre+tgt+".lora_A.weight"),ten(pre+tgt+".lora_B.weight"))
print("maker",tgt,"change shape",Pm.shape,"size",round(float(np.linalg.norm(Pm)),3))
for nm in sorted(T):
    if not nm.endswith(".lora_a"): continue
    a=np.array(T[nm].data,dtype=np.float32);bb=np.array(T[nm[:-1]+"b"].data,dtype=np.float32)
    if a.ndim!=2: continue
    Pg=P(a,bb)
    if Pg.shape!=Pm.shape: continue
    d=float(np.linalg.norm(Pg-Pm)/np.linalg.norm(Pm))
    if d<0.5: print("   MATCHES",nm,round(d,6))
print("same-shape add-on parts checked")

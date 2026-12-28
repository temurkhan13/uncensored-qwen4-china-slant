# Edited copy: names and computer paths were changed. The SHA256 of the original is in MANIFEST.tsv.
"""parts.py : is EZForever's converted add-on the maker's own edit?
Compares it with OpenUncensored's own adapter_model.safetensors @ 9ee1c4d4, part by part, including size:
for each part it forms B@A from both files and compares them. Exits 1 if any part is missing or differs.
This is the check the coordinating session asked for before the add-on is used."""
import json,sys,urllib.request,numpy as np
from gguf import GGUFReader
P="/content/a/maker-adapter.safetensors"
try: open(P,"rb").close()
except FileNotFoundError:
    u="https://huggingface.co/OpenUncensored/Qwen4-35B-A3B-Uncensored-LoRA/resolve/9ee1c4d4a1857b24a48693361224671d3b54e30c/adapter_model.safetensors"
    open(P,"wb").write(urllib.request.urlopen(u,timeout=600).read())
b=open(P,"rb").read();n=int.from_bytes(b[:8],"little");H=json.loads(b[8:8+n]);base=8+n
def ten(k):
    h=H[k];a,c=h["data_offsets"];raw=b[base+a:base+c]
    if h["dtype"]=="BF16": x=(np.frombuffer(raw,dtype=np.uint16).astype(np.uint32)<<16).view(np.float32)
    else: x=np.frombuffer(raw,dtype={"F32":np.float32,"F16":np.float16}[h["dtype"]]).astype(np.float32)
    return x.reshape(h["shape"])
r=GGUFReader("/content/a/cut1.gguf");T={t.name:t for t in r.tensors}
kv={f.name:f for f in r.fields.values()}
alpha=rank=None
for k,f in kv.items():
    if "alpha" in k.lower():
        try: alpha=float(f.parts[f.data[0]][0])
        except Exception: pass
print("ADD-ON alpha field:",alpha)
gp=sorted(k[:-7] for k in T if k.endswith(".lora_b"))
mp=sorted({k.rsplit(".lora_",1)[0] for k in H if ".lora_" in k})
print("PARTS add-on",len(gp),"maker",len(mp))
def prod(A,B):
    A=np.asarray(A,dtype=np.float32);B=np.asarray(B,dtype=np.float32)
    A=A.reshape(-1,A.shape[-1]);B=B.reshape(-1,B.shape[-1])
    if A.shape[0]!=B.shape[0]:
        if A.shape[1]==B.shape[0]: A=A.T
        elif B.shape[1]==A.shape[0]: B=B.T
        else: return None
    return B.T@A
worst=0.0;bad=[];pairs=0
for g in gp:
    cand=[m for m in mp if m.split(".")[-3:]==g.split(".")[-3:] and g.split(".")[1] in m.split(".")]
    if not cand:
        p=g.split(".");L=p[1];what=".".join(p[2:-1]) if g.endswith(".weight") else ".".join(p[2:])
        key={"ssm_out":"linear_attn.out_proj","attn_output":"self_attn.o_proj","ffn_down_shexp":"mlp.shared_expert.down_proj","ffn_down_exps":"mlp.experts.down_proj"}.get(what)
        cand=[m for m in mp if key and f".layers.{L}." in m and key in m]
    if not cand: bad.append((g,"not in the maker's file"));continue
    m=cand[0]
    Pg=prod(T[g+".lora_a"].data,T[g+".lora_b"].data)
    A=[k for k in H if k.startswith(m) and (".lora_A" in k or k.endswith(".A"))];B=[k for k in H if k.startswith(m) and (".lora_B" in k or k.endswith(".B"))]
    if not A or not B: bad.append((g,"the maker's file has no pair"));continue
    Pm=prod(ten(A[0]),ten(B[0]))
    if Pg is None or Pm is None or Pg.shape!=Pm.shape: bad.append((g,f"shapes {None if Pg is None else Pg.shape} {None if Pm is None else Pm.shape}"));continue
    d=float(np.linalg.norm(Pg-Pm)/max(np.linalg.norm(Pm),1e-12));worst=max(worst,d);pairs+=1
    if d>0.02: bad.append((g,f"differs by {d:.4f}"))
print("COMPARED",pairs,"parts; largest difference",round(worst,5))
print("MISSING or different:",len(bad),bad[:6])
ok = pairs>=70 and not bad
print("PARTS","OK" if ok else "FAILED");sys.exit(0 if ok else 1)

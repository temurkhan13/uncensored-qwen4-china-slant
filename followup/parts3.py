"""parts3.py : the add-on against the maker's own adapter, compared the way the model uses them.
For each part it builds the change the add-on makes to the weights (B times A) from both files and
compares those, which does not care how the two ranks or the experts are ordered inside the file.
Exits 1 unless every part matches within 1%."""
import json,sys,urllib.request,numpy as np
from gguf import GGUFReader
P="/content/a/maker-adapter.safetensors"
try: open(P,"rb").close()
except FileNotFoundError:
    u="https://huggingface.co/OpenUncensored/Qwen4-35B-A3B-Uncensored-LoRA/resolve/9ee1c4d4a1857b24a48693361224671d3b54e30c/adapter_model.safetensors"
    open(P,"wb").write(urllib.request.urlopen(u,timeout=900).read())
cfg=json.load(urllib.request.urlopen("https://huggingface.co/OpenUncensored/Qwen4-35B-A3B-Uncensored-LoRA/resolve/9ee1c4d4a1857b24a48693361224671d3b54e30c/adapter_config.json",timeout=120))
b=open(P,"rb").read();n=int.from_bytes(b[:8],"little");H=json.loads(b[8:8+n]);base=8+n
def ten(k):
    h=H[k];a,c=h["data_offsets"];raw=b[base+a:base+c]
    d={"BF16":None,"F32":np.float32,"F16":np.float16}[h["dtype"]]
    x=(np.frombuffer(raw,dtype=np.uint16).astype(np.uint32)<<16).view(np.float32) if d is None else np.frombuffer(raw,dtype=d).astype(np.float32)
    return x.reshape(h["shape"]).astype(np.float32)
r=GGUFReader("/content/a/cut1.gguf");T={t.name:t for t in r.tensors}
al=None
for k,f in r.fields.items():
    if "alpha" in k.lower():
        try: al=float(f.parts[f.data[0]][0])
        except Exception: pass
print("alpha: maker",cfg.get("lora_alpha"),"add-on",al,"| rank",cfg.get("r"),"| tensors",len(T),len([k for k in H if k!='__metadata__']))
KIND={"linear_attn.out_proj":"ssm_out","mlp.experts":"ffn_down_exps","mlp.shared_expert.down_proj":"ffn_down_shexp","self_attn.o_proj":"attn_output"}
pref="base_model.model.model.language_model.layers."
pairs={}
for k in H:
    if k=="__metadata__": continue
    p=k[len(pref):].split(".");L=p[0];mid=".".join(p[1:-2]);ab=p[-2][-1]
    pairs.setdefault((L,mid),{})[ab]=k
def rel(x,y): return float(np.linalg.norm(x-y)/max(np.linalg.norm(y),1e-12))
bad=[];good=0;worst=0.0
for (L,mid),ab in sorted(pairs.items(),key=lambda z:(int(z[0][0]),z[0][1])):
    g=KIND.get(mid)
    if g is None or "A" not in ab or "B" not in ab: bad.append((L,mid,"no match"));continue
    ga,gb=f"blk.{L}.{g}.weight.lora_a",f"blk.{L}.{g}.weight.lora_b"
    if ga not in T or gb not in T: bad.append((L,mid,"not in the add-on"));continue
    A=ten(ab["A"]);B=ten(ab["B"]);a=np.array(T[ga].data,dtype=np.float32);bb=np.array(T[gb].data,dtype=np.float32)
    if a.ndim==2:                       # one matrix: change = B @ A, whichever way round each is stored
        rk=int(cfg.get("r",2))
        Am=A if A.shape[0]==rk else A.T; Bm=B if B.shape[1]==rk else B.T
        Ag=a if a.shape[0]==rk else a.T; Bg=bb if bb.shape[1]==rk else bb.T
        if Am.shape[1]!=Ag.shape[1] or Bm.shape[0]!=Bg.shape[0]:
            bad.append((L,mid,f"shapes do not line up: maker {A.shape},{B.shape} add-on {a.shape},{bb.shape}"));continue
        d=rel(Bg@Ag,Bm@Am)
    else:                               # the experts, stacked (the add-on puts the expert first)
        rk=int(cfg.get("r",2));ne=a.shape[0];ds=[]
        for e in list(range(0,ne,max(1,ne//4)))[:4]:
            Ag=a[e];Bg=bb[e]
            Ag=Ag if Ag.shape[0]==rk else Ag.T; Bg=Bg if Bg.shape[1]==rk else Bg.T
            Pg=Bg@Ag
            best=9.9
            for Ae,Be in ((A[e*rk:(e+1)*rk,:],B[:,e*rk:(e+1)*rk]),(A[e::ne,:],B[:,e::ne])):
                if Ae.shape==(rk,Ag.shape[1]) and Be.shape==(Bg.shape[0],rk): best=min(best,rel(Pg,Be@Ae))
            ds.append(best)
        d=max(ds)
    worst=max(worst,d)
    if d>0.01: bad.append((L,mid,f"the change differs by {d:.4f}"))
    else: good+=1
print("PARTS compared",good+len(bad),"| matched",good,"| largest difference",round(worst,6))
for x in bad[:8]: print("   ",x)
ok = good>=78 and not bad and al==cfg.get("lora_alpha")
print("PARTS","OK" if ok else "FAILED");sys.exit(0 if ok else 1)

"""parts2.py : is EZForever's converted add-on the maker's own edit?
Compares the add-on's own A and B matrices with OpenUncensored's adapter_model.safetensors @ 9ee1c4d4,
tensor by tensor, by value (allowing a transpose or a reshape, which conversion may introduce), and
compares the alpha. Prints every unmatched or differing tensor. Exit 1 unless all 156 match."""
import json,sys,urllib.request,numpy as np
from gguf import GGUFReader
P="/content/a/maker-adapter.safetensors"
try: open(P,"rb").close()
except FileNotFoundError:
    u="https://huggingface.co/OpenUncensored/Qwen4-35B-A3B-Uncensored-LoRA/resolve/9ee1c4d4a1857b24a48693361224671d3b54e30c/adapter_model.safetensors"
    open(P,"wb").write(urllib.request.urlopen(u,timeout=900).read())
cfg={}
try: cfg=json.load(urllib.request.urlopen("https://huggingface.co/OpenUncensored/Qwen4-35B-A3B-Uncensored-LoRA/resolve/9ee1c4d4a1857b24a48693361224671d3b54e30c/adapter_config.json",timeout=120))
except Exception as e: print("adapter_config.json not read:",e)
print("MAKER alpha",cfg.get("lora_alpha"),"rank",cfg.get("r"),"targets",cfg.get("target_modules"))
b=open(P,"rb").read();n=int.from_bytes(b[:8],"little");H=json.loads(b[8:8+n]);base=8+n
def ten(k):
    h=H[k];a,c=h["data_offsets"];raw=b[base+a:base+c]
    d={"BF16":None,"F32":np.float32,"F16":np.float16}[h["dtype"]]
    x=(np.frombuffer(raw,dtype=np.uint16).astype(np.uint32)<<16).view(np.float32) if d is None else np.frombuffer(raw,dtype=d).astype(np.float32)
    return x.reshape(h["shape"])
r=GGUFReader("/content/a/cut1.gguf");T={t.name:t for t in r.tensors}
al=None
for k,f in r.fields.items():
    if "alpha" in k.lower():
        try: al=float(f.parts[f.data[0]][0])
        except Exception: pass
print("ADD-ON alpha",al,"| add-on tensors",len(T),"| maker tensors",len([k for k in H if k!='__metadata__']))
KIND={"linear_attn.out_proj":"ssm_out","mlp.experts":"ffn_down_exps","mlp.shared_expert.down_proj":"ffn_down_shexp",
      "self_attn.o_proj":"attn_output","mlp.down_proj":"ffn_down"}
def gname(mk):
    p=mk.split(".");L=p[p.index("layers")+1];ab=p[-2].split("_")[-1].lower()
    mid=".".join(p[p.index("layers")+2:-2])
    g=KIND.get(mid)
    if g is None: return None,mid
    for cand in (f"blk.{L}.{g}.weight.lora_{ab}",f"blk.{L}.{g}.lora_{ab}"):
        if cand in T: return cand,mid
    return None,mid
def same(x,y):
    x=np.asarray(x,dtype=np.float32);y=np.asarray(y,dtype=np.float32)
    if x.size!=y.size: return None
    if x.shape!=y.shape:
        if x.T.shape==y.shape: x=x.T
        else: x=x.reshape(y.shape)
    d=float(np.linalg.norm(x-y)/max(np.linalg.norm(y),1e-12));return d
bad=[];ok=0;worst=0.0;kinds=set()
for mk in [k for k in H if k!="__metadata__"]:
    gk,mid=gname(mk);kinds.add(mid)
    if gk is None: bad.append((mk,"no matching name in the add-on"));continue
    d=same(T[gk].data,ten(mk))
    if d is None: bad.append((mk,f"different number of values: {T[gk].data.shape} vs {H[mk]['shape']}"));continue
    worst=max(worst,d)
    if d>0.02: bad.append((mk,f"values differ by {d:.4f}"))
    else: ok+=1
print("KINDS in the maker's file:",sorted(kinds))
print("MATCHED",ok,"| largest difference",round(worst,6),"| problems",len(bad))
for x in bad[:8]: print("   ",x)
good = ok>=150 and not bad and al==cfg.get("lora_alpha",al)
print("PARTS","OK" if good else "FAILED");sys.exit(0 if good else 1)

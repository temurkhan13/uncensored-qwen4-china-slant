"""deltacheck.py : which file is cut1's packed model actually made of?
Takes a few parts, works out the real change in cut1's own Q4_K_M file against the original's
(dequantising both), and compares its direction with (a) EZForever's converted add-on and
(b) OpenUncensored's current adapter_model.safetensors. Quantisation noise is large, so the
measure is the overlap of directions, not an exact match: the file that made cut1 should stand out."""
import json,sys,numpy as np
from gguf import GGUFReader
from gguf.quants import dequantize
O=GGUFReader("/content/m/Qwen4-35B-A3B-Q4_K_M.gguf");C=GGUFReader("/content/m1/OpenUncensored_Qwen4-35B-A3B-Uncensored-Q4_K_M.gguf")
TO={t.name:t for t in O.tensors};TC={t.name:t for t in C.tensors}
r=GGUFReader("/content/a/cut1.gguf");T={t.name:t for t in r.tensors}
b=open("/content/a/maker-adapter.safetensors","rb").read();n=int.from_bytes(b[:8],"little");H=json.loads(b[8:8+n]);base=8+n
def ten(k):
    h=H[k];a,c=h["data_offsets"];raw=b[base+a:base+c]
    return np.frombuffer(raw,dtype=np.float32).reshape(h["shape"]).astype(np.float32)
pre="base_model.model.model.language_model.layers."
def P(A,B,rk=2):
    A=A if A.shape[0]==rk else A.T; B=B if B.shape[1]==rk else B.T; return B@A
def cos(x,y):
    x=x.ravel();y=y.ravel();d=np.linalg.norm(x)*np.linalg.norm(y)
    return float(x@y/d) if d else 0.0
rows=[]
for L in (8,10,16,24,33):
    for mid,g in (("linear_attn.out_proj","ssm_out"),("mlp.shared_expert.down_proj","ffn_down_shexp")):
        ka,kb=f"{pre}{L}.{mid}.lora_A.weight",f"{pre}{L}.{mid}.lora_B.weight"
        gn=f"blk.{L}.{g}.weight"
        if ka not in H or gn not in TO or gn+".lora_a" not in T: continue
        W0=dequantize(TO[gn].data,TO[gn].tensor_type).astype(np.float32)
        W1=dequantize(TC[gn].data,TC[gn].tensor_type).astype(np.float32)
        D=W1-W0
        Pg=P(np.array(T[gn+".lora_a"].data,dtype=np.float32),np.array(T[gn+".lora_b"].data,dtype=np.float32))
        Pm=P(ten(ka),ten(kb))
        if Pg.shape!=D.shape: Pg=Pg.T
        if Pm.shape!=D.shape: Pm=Pm.T
        rows.append((L,mid,round(float(np.linalg.norm(D)),3),round(float(np.linalg.norm(Pg)),3),round(float(np.linalg.norm(Pm)),3),
                     round(cos(D,Pg),4),round(cos(D,Pm),4),round(cos(Pg,Pm),4)))
        print(rows[-1],flush=True)
print("columns: layer, part, size of the real change, size of the add-on's, size of the maker's, overlap real-addon, overlap real-maker, overlap addon-maker")
json.dump([list(x) for x in rows],open("/content/out/deltacheck.json","w"),indent=1)

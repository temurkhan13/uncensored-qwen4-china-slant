"""weightscut2.py : yardstick B for cut2, which has no add-on. Compares its own Q4_K_M file with the
original's, part by part: how large the change is, over the parts it changed. Same measure as weights.py."""
import json,numpy as np
from gguf import GGUFReader
from gguf.quants import dequantize
A=GGUFReader("/content/m/Qwen4-35B-A3B-Q4_K_M.gguf");B=GGUFReader("/content/m2/kitaniai_Qwen4-35B-A3B-Uncensored-Q4_K_M.gguf")
TA={t.name:t for t in A.tensors};TB={t.name:t for t in B.tensors}
num=0.0;den=0.0;parts=0;worst=("",0.0)
for n,a in TA.items():
    b=TB.get(n)
    if b is None or a.tensor_type!=b.tensor_type: continue
    if bytes(a.data)==bytes(b.data): continue
    x=dequantize(a.data,a.tensor_type).astype(np.float32);y=dequantize(b.data,b.tensor_type).astype(np.float32)
    d=float(np.square(y-x).sum());w=float(np.square(x).sum());num+=d;den+=w;parts+=1
    r=(d/w)**.5
    if r>worst[1]: worst=(n,r)
out={"cut2":{"parts":parts,"relative size of the change":{"1.0":round((num/den)**.5,6) if den else None,},"largest part":{"1.0":[worst[0],round(worst[1],4)]}}}
print("cut2",json.dumps(out["cut2"]))
try: o=json.load(open("/content/out/weights.json"))
except Exception: o={}
o.update(out);json.dump(o,open("/content/out/weights.json","w"),indent=1)

import json,numpy as np
from gguf import GGUFReader
b=open("/content/a/maker-adapter.safetensors","rb").read();n=int.from_bytes(b[:8],"little");H=json.loads(b[8:8+n])
ks=[k for k in H if k!="__metadata__"]
print("MAKER keys",len(ks))
for k in sorted(ks)[:8]: print("  ",k,H[k]["shape"],H[k]["dtype"])
print("MAKER metadata:",json.dumps(H.get("__metadata__",{}))[:300])
r=GGUFReader("/content/a/cut1.gguf")
print("GGUF fields:",[f for f in r.fields][:12])
for f in r.fields.values():
    try: print("   field",f.name,"=",f.parts[f.data[0]][:4])
    except Exception: pass
ts=sorted(t.name for t in r.tensors)
print("GGUF tensors",len(ts))
T={t.name:t for t in r.tensors}
for nme in ts[:8]: print("  ",nme,T[nme].shape,T[nme].tensor_type)

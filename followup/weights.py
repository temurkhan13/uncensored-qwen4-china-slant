"""weights.py : yardstick B, the size of the weight change, the same way for every version.
For each add-on: reads lora_a and lora_b, forms the change dW = scale * B@A for each part, and
compares it with that part's own weights in the original Q4_K_M file (dequantised part by part).
Prints, per version: parts changed, the relative size of the change over the parts it touches
(sqrt of sum of squares of the change, divided by the same for the original weights), and the
largest single-part value. Reads the big file one part at a time, so memory stays small."""
import sys,json,numpy as np
from gguf import GGUFReader
from gguf.quants import dequantize
M="/content/m/Qwen4-35B-A3B-Q4_K_M.gguf"
VS=json.loads(sys.argv[1]) if len(sys.argv)>1 else {"cut1":[0.25,0.5,0.75,1.0],"mrfake":[1.0],"nchap":[1.0],"ossw":[1.0],"rocker":[1.0]}
base=GGUFReader(M);B={t.name:t for t in base.tensors}
out={}
for name,scales in VS.items():
    r=GGUFReader(f"/content/a/{name}.gguf");T={t.name:t for t in r.tensors}
    al=None
    for k,fl in r.fields.items():
        if "alpha" in k.lower():
            try: al=float(fl.parts[fl.data[0]][0])
            except Exception: al=None
    parts=[k[:-7] for k in T if k.endswith(".lora_b")]
    num={s:0.0 for s in scales};den=0.0;worst={s:("",0.0) for s in scales};miss=[]
    for p in sorted(parts):
        a,b=T.get(p+".lora_a"),T.get(p+".lora_b")
        if p not in B or a is None or b is None: miss.append(p);continue
        A=np.array(a.data,dtype=np.float32);Bm=np.array(b.data,dtype=np.float32)
        A=A.reshape(-1,A.shape[-1]);Bm=Bm.reshape(-1,Bm.shape[-1])
        rk=min(A.shape);g=(al/rk) if al else 1.0;Bm=Bm*g
        w=dequantize(B[p].data,B[p].tensor_type).astype(np.float32)
        d2=float(np.square(Bm.T@A if Bm.shape[0]==A.shape[0] else Bm@A).sum()) if Bm.shape[0]==A.shape[0] or Bm.shape[1]==A.shape[0] else None
        if d2 is None: miss.append(p);continue
        w2=float(np.square(w).sum());den+=w2
        for s in scales:
            v=s*s*d2;num[s]+=v
            rel=(v/w2)**.5
            if rel>worst[s][1]: worst[s]=(p,rel)
    out[name]={"parts":len(parts)-len(miss),"not read":len(miss),
      "relative size of the change":{str(s):round((num[s]/den)**.5,6) for s in scales},
      "alpha divided by rank applied":bool(al),
      "largest part":{str(s):[worst[s][0],round(worst[s][1],4)] for s in scales}}
    print(name,json.dumps(out[name]),flush=True)
json.dump(out,open("/content/out/weights.json","w"),indent=1)

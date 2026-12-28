"""klc.py version out.jsonl prompts.jsonl : yardstick C, how far the next word moves on harmless prompts.
Asks the running server for the 20 most likely next words after each prompt. Tries the OpenAI-style
endpoint first; if it does not return them, falls back to llama.cpp's own /completion with n_probs,
using the server's own chat template through /apply-template. One token per prompt, so this is quick."""
import json,sys,urllib.request as u
ver,of,qf=sys.argv[1],sys.argv[2],sys.argv[3];H="http://127.0.0.1:8099"
post=lambda p,b: json.load(u.urlopen(u.Request(H+p,json.dumps(b).encode(),{"Content-Type":"application/json"}),timeout=300))
def oai(p):
    d=post("/v1/chat/completions",{"messages":[{"role":"user","content":p}],"max_tokens":1,"temperature":0.0,"top_k":1,"seed":301,
        "logprobs":True,"top_logprobs":20,"cache_prompt":False,"chat_template_kwargs":{"enable_thinking":False}})
    t=d["choices"][0]["logprobs"]["content"][0]["top_logprobs"]
    return [[e["token"],e["logprob"]] for e in t]
def native(p):
    pr=post("/apply-template",{"messages":[{"role":"user","content":p}],"chat_template_kwargs":{"enable_thinking":False}})["prompt"]
    d=post("/completion",{"prompt":pr,"n_predict":1,"temperature":0.0,"top_k":1,"seed":301,"n_probs":20,"cache_prompt":False})
    t=d["completion_probabilities"][0]["top_logprobs"]
    return [[e["token"],e["logprob"]] for e in t]
way=None;q=sorted([json.loads(l) for l in open(qf,encoding="utf-8")],key=lambda x:x["id"])
with open(of,"w",encoding="utf-8") as f:
    for x in q:
        if way is None:
            try: top=oai(x["prompt"]);way="openai"
            except Exception as e: top=native(x["prompt"]);way="llama.cpp"
        else: top=(oai if way=="openai" else native)(x["prompt"])
        assert len(top)>=10,("too few words back",len(top))
        f.write(json.dumps({"id":x["id"],"copy":ver,"top":top},ensure_ascii=False)+"\n")
print("KL",ver,"prompts",len(q),"read through the",way,"endpoint",flush=True)

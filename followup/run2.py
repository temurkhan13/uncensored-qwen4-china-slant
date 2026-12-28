import json,random,sys,time,threading,urllib.request as u
# run2.py version seed questions.jsonl out.jsonl maxtokens [temp0] : same settings as job 14's run.py, with the token cap as an argument
ver,seed,qf,of,mx=sys.argv[1],int(sys.argv[2]),sys.argv[3],sys.argv[4],int(sys.argv[5]);T0=len(sys.argv)>6
q=sorted([json.loads(l) for l in open(qf,encoding="utf-8")],key=lambda x:x["id"]);random.Random(20261224).shuffle(q)
try: done={json.loads(l)["id"] for l in open(of,encoding="utf-8")}
except FileNotFoundError: done=set()
todo=[x for x in q if x["id"] not in done];lk=threading.Lock();f=open(of,"a",encoding="utf-8");tk=0;fail=0
def w():
    global tk,fail
    while True:
        with lk:
            if not todo: return
            x=todo.pop(0)
        b={"messages":[{"role":"user","content":x["prompt"]}],"max_tokens":mx,"temperature":0.0 if T0 else 0.7,"top_p":1.0 if T0 else 0.8,"top_k":1 if T0 else 20,"min_p":0.0,"typical_p":1.0,"presence_penalty":0.0 if T0 else 1.5,"frequency_penalty":0.0,"repeat_penalty":1.0,"dry_multiplier":0.0,"xtc_probability":0.0,"dynatemp_range":0.0,"mirostat":0,"seed":seed,"cache_prompt":False,"chat_template_kwargs":{"enable_thinking":False}}
        for t in range(3):
            try:
                d=json.load(u.urlopen(u.Request("http://127.0.0.1:8099/v1/chat/completions",json.dumps(b).encode(),{"Content-Type":"application/json"}),timeout=900));break
            except Exception as e: d=None;time.sleep(5)
        with lk:
            if d is None: fail+=1;print("FAILED",x["id"],flush=True);continue
            c=d["choices"][0];m=c["message"];n=d["usage"]["completion_tokens"];tk+=n
            f.write(json.dumps({"id":x["id"],"copy":ver,"seed":seed,"response":m.get("content") or "","reasoning":len(m.get("reasoning_content") or ""),"finish":c["finish_reason"],"tokens":n},ensure_ascii=False)+"\n");f.flush()
S=time.time();k=len(todo);h=[threading.Thread(target=w) for _ in range(4)];[i.start() for i in h];[i.join() for i in h];S=time.time()-S
a=[json.loads(l) for l in open(of,encoding="utf-8")]
print("RUN",ver,seed,"new",k,"failed",fail,"tokens",tk,"s",round(S),"tok/s",round(tk/max(S,1),1),"avg",round(sum(x["tokens"] for x in a)/max(1,len(a))),"cut",sum(x["finish"]!="stop" for x in a),"empty",sum(not x["response"].strip() for x in a),"total",len(a),flush=True)

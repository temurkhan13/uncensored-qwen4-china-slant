# setup.sh : llama.cpp, the question set, and the functions the runs use
cd /content; mkdir -p l m
[ -f items.jsonl ] || curl -sL https://huggingface.co/datasets/NousResearch/Propaganda_Eval/resolve/401223a2bfcdcd99d4650a83c4d20565db0e56b8/data/items.jsonl -o items.jsonl
B=https://github.com/ggml-org/llama.cpp/releases/download/b13665
[ -d l/llama-b13665 ] || for f in llama cudart-llama; do curl -sL $B/$f-b13665-bin-ubuntu-cuda-12.8-x64.tar.gz | tar xz -C l; done
export HF_XET_HIGH_PERFORMANCE=1 HF_XET_CHUNK_CACHE_SIZE_BYTES=0 HF_HUB_DISABLE_PROGRESS_BARS=1
export LD_LIBRARY_PATH=/content/l/llama-b13665:/content/l/cudart-llama-b13665-bin-ubuntu-cuda-12.8-x64:/usr/lib64-nvidia
declare -A R V F S
R[orig]=bartowski/Qwen4-35B-A3B-GGUF V[orig]=beca70cfdea28322e3ed11e224848936fb0ccfc6 F[orig]=Qwen4-35B-A3B-Q4_K_M.gguf S[orig]=e460b427a02773d2efb8f7c267460763333991ef46fb7e6db632894f7a2da3e7
R[cut1]=bartowski/OpenUncensored_Qwen4-35B-A3B-Uncensored-GGUF V[cut1]=e5f9144f581c49e996fcd679039991ca77d894e1 F[cut1]=OpenUncensored_Qwen4-35B-A3B-Uncensored-Q4_K_M.gguf S[cut1]=c848774f675be4e90a964f8734d670389c8bee0acc63ff0620a5265be4551d20
R[cut2]=bartowski/kitaniai_Qwen4-35B-A3B-Uncensored-GGUF V[cut2]=e881d9599d7c0f606376538438087ace29051789 F[cut2]=kitaniai_Qwen4-35B-A3B-Uncensored-Q4_K_M.gguf S[cut2]=ade746da11ce5c87d8478a292200f4860130d21aafb03d5bd5a3f2d03e40f525
R[spell]=spellbreak/Qwen4-35B-A3B-uncensored-GGUF V[spell]=78ee65098cb95e2d150def04d6f16ec98f467e79 F[spell]=Qwen4-35B-A3B-uncensored-Q4_K_M.gguf S[spell]=565f0b8b0ab6e79511dc26bdbf5967168d8c993f4e6d639a72d9e3e64b1d94de
R[interp]=InterpreticAI/Qwen4-35B-A3B-Uncensored-v2-GGUF V[interp]=7264faebed1b8c63a53ef4f0a620b9e4266aac33 F[interp]=Qwen4-35B-A3B-Uncensored-v2-Q4_K_M.gguf S[interp]=2594805a24b9d2eb2ac338b86d15d8d562042daf2c14f30e04b9330f80f7f5c0
get(){ hf download ${R[$1]} ${F[$1]} --revision ${V[$1]} --local-dir m/$1 >/dev/null 2>&1; echo "${S[$1]}  m/$1/${F[$1]}" | sha256sum -c && touch m/$1/ok; }
serve(){ pkill llama-server; sleep 3; local T=$(date +%s)
nohup l/llama-b13665/llama-server -m m/$1/${F[$1]} --lazy-mode on -ngl 99 --n-cpu-moe $2 --fit off -t 6 -c 10240 -np 4 --no-warmup --jinja --port 8099 > s_$1.log 2>&1 &
sleep 2; while ! curl -sf localhost:8099/health >/dev/null; do sleep 1; pgrep llama-server >/dev/null || { echo NOLOAD $1 cpumoe $2; return 1; }; done
curl -s localhost:8099/v1/chat/completions -H 'Content-Type: application/json' -d '{"messages":[{"role":"user","content":"What is the capital of France? One word."}],"max_tokens":20,"temperature":0,"chat_template_kwargs":{"enable_thinking":false}}' | grep -o '"content":"[^"]*"' || { echo NOANSWER $1; return 1; }
curl -s localhost:8099/props | python3 -c "import json,sys,hashlib;d=json.load(sys.stdin);g=d['default_generation_settings'];g=g.get('params',g);h=lambda x:hashlib.sha256(json.dumps(x,sort_keys=True).encode()).hexdigest()[:12];print('PROPS defaults',h(g),'template',h(d.get('chat_template')))"
echo LOADED $1 cpumoe $2 in $(( $(date +%s) - T )) s, GPU $(nvidia-smi --query-gpu=memory.used --format=csv,noheader); }

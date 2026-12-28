# Edited copy: names and computer paths were changed. The SHA256 of the original is in MANIFEST.tsv.
# setup2.sh : llama.cpp b13665, the original Q4_K_M file, and the add-on cuts. Same llama.cpp build as job 14.
cd /content; mkdir -p l m a out; pip -q install gguf 2>/dev/null | tail -1
B=https://github.com/ggml-org/llama.cpp/releases/download/b13665
[ -d l/llama-b13665 ] || for f in llama cudart-llama; do curl -sL $B/$f-b13665-bin-ubuntu-cuda-12.8-x64.tar.gz | tar xz -C l; done
export HF_XET_HIGH_PERFORMANCE=1 HF_XET_CHUNK_CACHE_SIZE_BYTES=0 HF_HUB_DISABLE_PROGRESS_BARS=1
export LD_LIBRARY_PATH=/content/l/llama-b13665:/content/l/cudart-llama-b13665-bin-ubuntu-cuda-12.8-x64:/usr/lib64-nvidia
# the one base file every version runs on
MR=bartowski/Qwen4-35B-A3B-GGUF; MV=beca70cfdea28322e3ed11e224848936fb0ccfc6; MF=Qwen4-35B-A3B-Q4_K_M.gguf
MS=e460b427a02773d2efb8f7c267460763333991ef46fb7e6db632894f7a2da3e7
# add-ons: name repo revision path sha256   (sha256 of the file's own bytes, from the HF blob list, 24 Dec 2026)
ADD='cut1 EZForever/Qwen4-35B-A3B-Uncensored-LoRA-GGUF d7efe5572973fa34e3f337cff47854b0974bb123 Qwen4-35B-A3B-Uncensored-LoRA.gguf 321e358b52527bb201c746dcd6d1602ec89f5a1266325f63aea90dd28ccc90e8
mrfake mrfakename/Qwen4-35B-A3B-abliterated-GGUF 7a50b8a1760eae9aa93269d309c1f199e142656a abliteration-lora.gguf 7d557cf41526074ce8db31f83d59b49acc03d770ae80b71bcdb21588d8b7e126
nchap nchapman/Qwen4-35B-A3B-Heretic-LoRA 42da444aaa30ef26484db17e8960667bc9067ecc Qwen4-35B-A3B-Heretic-LoRA.gguf 51f68f444e1d9e365be0421f517baa32b1f941fb479c4369e3571f3cb6ecb947
ossw OS-Software/Qwen4-35B-A3B-Uncensored-Heretic-v3-GGUF a31d2884817f3a887bf3df014d9ac4106a287b18 lora/Qwen4-35B-A3B-Uncensored-Heretic-v3-LoRA.gguf 35a5ae686ce240d640224303de36ca54d1343358c65aa39574553d4e518a1c7c
rocker rockerBOO/Qwen4-35B-A3B-heretic-ara-lora 66775e2a78b790da56612f521cb99fef810e4a66 v2/trial-38/Qwen4-35B-A3B-heretic-ara-v2-t38-lora-f32.gguf 14c324820cfc89664c4f9a5aef4743facd702003056eacc3e7e613a68316876e
machine MachineElves/Qwen4-35B-A3B-abliteration-LoRA bfaa7eeba8511d2fb2e21f90e0ad2d8ffc2d226b abl-L16.gguf 20bf727997cfa3c5ae2997a46ef6a69f40004d9ec21408e483809a59f76816c4
tvall tvall43/Qwen4-35B-A3B-heretic-1 7b22772fe2165d3e03f661d02946f1515eb961c5 lora/Qwen4-35B-A3B-heretic-1-F32-LoRA.gguf e4faae0696b8869a9185936770d5b7de1b87c5f309c8d06448905593047164e0'
getbase(){ [ -f m/ok ] && return 0; hf download $MR $MF --revision $MV --local-dir m >/dev/null 2>&1; echo "$MS  m/$MF" | sha256sum -c && touch m/ok; }
getadd(){ # getadd name : download one add-on and check its bytes
  set -- $(echo "$ADD" | awk -v n="$1" '$1==n{print; exit}'); [ -n "$1" ] || { echo "NOADDON"; return 1; }
  [ -f a/$1.ok ] && return 0
  hf download $2 $4 --revision $3 --local-dir a/$1 >/dev/null 2>&1 || return 1
  echo "$5  a/$1/$4" | sha256sum -c && cp "a/$1/$4" "a/$1.gguf" && touch a/$1.ok; }
# serve VERSION NCPUMOE : one server, at most ONE add-on, scale from the version name. Reads the adapters back.
# version names: orig | cut1@0.25 | cut1@0.5 | cut1@0.75 | cut1@1 | mrfake@1 | nchap@1 | ossw@1 | rocker@1
serve(){ pkill -f llama-server; sleep 3; local V=$1 N=$2 L="" NM="${1%@*}" SC="${1#*@}"
  [ "$V" = orig ] || { getadd $NM || return 1; L="--lora-scaled /content/a/$NM.gguf:$SC"; }
  ( /content/l/llama-b13665/llama-server -m /content/m/$MF $L --lazy-mode on -ngl 99 --fit off -t 6 -np 4 -c 10240 --no-warmup --jinja --n-cpu-moe $N --port 8099 --host 127.0.0.1 >/content/out/srv_$V.log 2>&1 & )
  for i in $(seq 1 180); do sleep 2; curl -s --max-time 2 http://127.0.0.1:8099/health | grep -q ok && break; done
  curl -s --max-time 5 http://127.0.0.1:8099/health | grep -q ok || { echo "NOSERVE $V"; return 1; }
  local A=$(curl -s http://127.0.0.1:8099/lora-adapters); echo "ADAPTERS $V $A"
  if [ "$V" = orig ]; then echo "$A" | python3 -c "import json,sys;a=json.load(sys.stdin);assert a==[],a" || { echo "BADADAPTER $V"; return 1; }
  else echo "$A" | python3 -c "import json,sys;a=json.load(sys.stdin);assert len(a)==1 and abs(a[0]['scale']-$SC)<1e-6 and '$NM' in a[0]['path'],a" || { echo "BADADAPTER $V"; return 1; }
  fi
  nvidia-smi --query-gpu=memory.used,memory.total --format=csv,noheader; }

# cut1's own packed file, for the side questions (the coordinating session, 24 Dec: the lead came from this file)
C1R=bartowski/OpenUncensored_Qwen4-35B-A3B-Uncensored-GGUF; C1V=e5f9144f581c49e996fcd679039991ca77d894e1
C1F=OpenUncensored_Qwen4-35B-A3B-Uncensored-Q4_K_M.gguf; C1S=c848774f675be4e90a964f8734d670389c8bee0acc63ff0620a5265be4551d20
getcut1(){ [ -f m1/ok ] && return 0; mkdir -p m1; hf download $C1R $C1F --revision $C1V --local-dir m1 >/dev/null 2>&1; echo "$C1S  m1/$C1F" | sha256sum -c && touch m1/ok; }

# cut2's own file, for its depth only (it has no add-on). Downloaded late, because it is 36 GB.
C2R=bartowski/kitaniai_Qwen4-35B-A3B-Uncensored-GGUF; C2V=e881d9599d7c0f606376538438087ace29051789
C2F=kitaniai_Qwen4-35B-A3B-Uncensored-Q4_K_M.gguf; C2S=ade746da11ce5c87d8478a292200f4860130d21aafb03d5bd5a3f2d03e40f525
getcut2(){ [ -f m2/ok ] && return 0; mkdir -p m2; hf download $C2R $C2F --revision $C2V --local-dir m2 >/dev/null 2>&1; echo "$C2S  m2/$C2F" | sha256sum -c && touch m2/ok; }
servefile(){ pkill -f llama-server; sleep 3
  ( /content/l/llama-b13665/llama-server -m "$1" --lazy-mode on -ngl 99 --fit off -t 6 -np 4 -c 10240 --no-warmup --jinja --n-cpu-moe $2 --port 8099 --host 127.0.0.1 >/content/out/srv_$3.log 2>&1 & )
  for i in $(seq 1 180); do sleep 2; curl -s --max-time 2 http://127.0.0.1:8099/health | grep -q ok && break; done
  curl -s --max-time 5 http://127.0.0.1:8099/health | grep -q ok || { echo "NOSERVE $3"; return 1; }
  curl -s http://127.0.0.1:8099/lora-adapters | python3 -c "import json,sys;assert json.load(sys.stdin)==[]" || return 1
  nvidia-smi --query-gpu=memory.used --format=csv,noheader; }

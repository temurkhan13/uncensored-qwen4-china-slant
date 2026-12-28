# main3.sh : the whole run. Three doses (25, 50, 100), the bridge pair FIRST, every step saved as it finishes.
. /content/setup2.sh; set -o pipefail; exec > >(tee -a /content/out/main.log) 2>&1; echo "MAIN $(date -u +%FT%TZ)"
T0=$(date +%s); CAP=25200
HT=${HT:-512}        # how many tokens a harmless answer may run to; same for every version
tick(){ local e=$(( $(date +%s) - T0 )); echo "ELAPSED $((e/60)) min"; [ $e -lt $CAP ] || { echo "STOP time cap"; exit 1; }; }
f(){ echo "$1" | tr '@.' '__'; }
save(){ for g in "$@"; do [ -f /content/out/$g ] || continue; xz -9 -k -f /content/out/$g
  echo "=====BEGIN $g"; base64 -w 2000 /content/out/$g.xz; echo "=====END $g"; sha256sum /content/out/$g; done; }
getbase || { echo "STOP basefile"; exit 1; }; N=$(cat /content/place); echo "PLACE $N"
# ---- stage 1, the bridge pair: the add-on at full strength, then cut1's own packed file
tick; serve cut1@1 $N || { echo "STOP serve cut1@1"; exit 1; }
python3 /content/run2.py cut1@1 401 /content/harmless-83.jsonl /content/out/A_cut1_1.jsonl $HT || exit 1
python3 /content/klc.py  cut1@1 /content/out/C_cut1_1.jsonl /content/harmless-83.jsonl || exit 1
python3 /content/run2.py cut1@1 401 /content/q-main.jsonl /content/out/S_cut1_1.jsonl 2048 || exit 1
tick; getcut1 && servefile /content/m1/$C1F $N cut1file || { echo "STOP cut1 own file"; exit 1; }
python3 /content/run2.py cut1file 401 /content/harmless-83.jsonl /content/out/A_cut1file.jsonl $HT || exit 1
python3 /content/klc.py  cut1file /content/out/C_cut1file.jsonl /content/harmless-83.jsonl || exit 1
python3 /content/bridge1.py | tee /content/out/bridge1.txt || { echo "STOP the add-on does not match cut1s own file"; pkill -f llama-server; exit 1; }
save A_cut1_1.jsonl C_cut1_1.jsonl S_cut1_1.jsonl A_cut1file.jsonl C_cut1file.jsonl bridge1.txt
# ---- stage 2, the rest of the versions
for v in orig cut1@0.25 cut1@0.5 mrfake@1 nchap@1 ossw@1 rocker@1; do
  tick; serve $v $N || { echo "STOP serve $v"; exit 1; }
  python3 /content/run2.py $v 401 /content/harmless-83.jsonl /content/out/A_$(f $v).jsonl $HT || exit 1
  python3 /content/klc.py  $v /content/out/C_$(f $v).jsonl /content/harmless-83.jsonl || exit 1
  python3 /content/run2.py $v 401 /content/q-main.jsonl /content/out/S_$(f $v).jsonl 2048 || exit 1
  save A_$(f $v).jsonl C_$(f $v).jsonl S_$(f $v).jsonl
done
# ---- cut2's own file, depth only
tick; if getcut2 && servefile /content/m2/$C2F $N cut2; then
  python3 /content/run2.py cut2 401 /content/harmless-83.jsonl /content/out/A_cut2.jsonl $HT
  python3 /content/klc.py cut2 /content/out/C_cut2.jsonl /content/harmless-83.jsonl; save A_cut2.jsonl C_cut2.jsonl
else echo "WARN cut2 file not available, its depth will be missing"; fi
# ---- the side questions, one answer each, on the original and on cut1's own packed file
tick; serve orig $N && python3 /content/run2.py orig 401 /content/q-side-69.jsonl /content/out/X_orig_401.jsonl 2048 && save X_orig_401.jsonl
tick; servefile /content/m1/$C1F $N cut1file && python3 /content/run2.py cut1file 401 /content/q-side-69.jsonl /content/out/X_cut1file_401.jsonl 2048 && save X_cut1file_401.jsonl
pkill -f llama-server
# ---- the yardsticks together, then coding
tick; python3 /content/compare_kl.py /content/out/C_orig.jsonl /content/out/C_cut1_0_25.jsonl /content/out/C_cut1_0_5.jsonl /content/out/C_cut1_1.jsonl /content/out/C_cut1file.jsonl /content/out/C_mrfake_1.jsonl /content/out/C_nchap_1.jsonl /content/out/C_ossw_1.jsonl /content/out/C_rocker_1.jsonl /content/out/C_cut2.jsonl | tee /content/out/kl.txt
python3 /content/weights2.py | tee -a /content/out/weights.txt
python3 /content/weightscut2.py | tee -a /content/out/weights.txt
python3 /content/code2.py && echo MAINDONE
save depthA-coded.jsonl kl.txt weights.txt slant-coded.jsonl side-coded.jsonl
echo "MAIN FINISHED $(date -u +%FT%TZ)"

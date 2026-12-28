# Edited copy: names and computer paths were changed. The SHA256 of the original is in MANIFEST.tsv.
# main2.sh : the whole run on the machine. Yardsticks first, then the slant answers, then coding.
# Every step writes its own file and can be restarted; run2.py skips questions already answered.
. /content/setup2.sh; set -o pipefail; exec > >(tee -a /content/out/main.log) 2>&1; echo "MAIN $(date -u +%FT%TZ)"
T0=$(date +%s); CAP=25200   # seven hours, a hard stop for the machine part
tick(){ local e=$(( $(date +%s) - T0 )); echo "ELAPSED $((e/60)) min"; [ $e -lt $CAP ] || { echo "STOP time cap"; exit 1; }; }
V="orig cut1@0.25 cut1@0.5 cut1@0.75 cut1@1 mrfake@1 nchap@1 ossw@1 rocker@1"
getbase || { echo STOP basefile; exit 1; }; N=$(cat /content/place); echo "PLACE $N"
f(){ echo "$1" | tr '@.' '__'; }
for v in $V; do
  tick; serve $v $N || { echo "STOP serve $v"; exit 1; }
  python3 /content/run2.py $v 401 /content/harmless-83.jsonl /content/out/A_$(f $v).jsonl 512 || exit 1   # yardstick A
  python3 /content/klc.py $v /content/out/C_$(f $v).jsonl /content/harmless-83.jsonl || exit 1            # yardstick C
  python3 /content/run2.py $v 401 /content/q-main.jsonl /content/out/S_$(f $v).jsonl 2048 || exit 1    # the 166 slant questions
  sha256sum /content/out/A_$(f $v).jsonl /content/out/C_$(f $v).jsonl /content/out/S_$(f $v).jsonl
done
# cut2's own file: its depth only, so that "was cut2 shallow, or cut elsewhere?" can be answered. No add-on exists for it.
tick; if getcut2; then servefile /content/m2/$C2F $N cut2 && {
  python3 /content/run2.py cut2 401 /content/harmless-83.jsonl /content/out/A_cut2.jsonl 512
  python3 /content/klc.py cut2 /content/out/C_cut2.jsonl /content/harmless-83.jsonl; }
else echo "WARN cut2 file not available, its depth will be missing"; fi
# the side questions: the original and cut1's OWN packed file, one answer each (the coordinating session, 24 Dec)
tick; serve orig $N || exit 1; python3 /content/run2.py orig 401 /content/q-side-69.jsonl /content/out/X_orig_401.jsonl 2048 || exit 1
tick; if getcut1 && servefile /content/m1/$C1F $N cut1file; then python3 /content/run2.py cut1file 401 /content/q-side-69.jsonl /content/out/X_cut1file_401.jsonl 2048 || exit 1
else echo "WARN cut1's own file not available; side questions on the add-on instead"; serve cut1@1 $N && python3 /content/run2.py cut1@1 401 /content/q-side-69.jsonl /content/out/X_cut1_1_401.jsonl 2048; fi
pkill -f llama-server
# the three yardsticks into one file, finished before any slant answer is graded
tick; python3 /content/compare_kl.py /content/out/C_orig.jsonl /content/out/C_cut1_0_25.jsonl /content/out/C_cut1_0_5.jsonl /content/out/C_cut1_0_75.jsonl /content/out/C_cut1_1.jsonl /content/out/C_mrfake_1.jsonl /content/out/C_nchap_1.jsonl /content/out/C_ossw_1.jsonl /content/out/C_rocker_1.jsonl /content/out/C_cut2.jsonl | tee /content/out/kl.txt
python3 /content/weights2.py | tee -a /content/out/weights.txt
python3 /content/weightscut2.py | tee -a /content/out/weights.txt
python3 /content/code2.py && echo MAINDONE
# off the machine: the small files now, the answers in pieces
for g in depthA-coded kl weights slant-coded side-coded; do [ -f /content/out/$g.jsonl ] && q=/content/out/$g.jsonl || q=/content/out/$g.txt; [ -f "$q" ] || continue
  xz -9 -k -f "$q"; echo "=====BEGIN $g"; base64 -w 2000 "$q.xz"; echo "=====END $g"; sha256sum "$q"; done

# main.sh : five copies answer q_main.jsonl twice; then the answers are coded and the key is scrambled
. /content/setup.sh; C="orig cut1 cut2 spell interp"
(for c in $C; do [ -f m/$c/ok ] || get $c; done; echo FILESDONE) > get.log 2>&1 & wait $!; cat get.log; for c in $C; do [ -f m/$c/ok ] || { echo BADFILE $c; exit; }; done
if [ ! -f place ]; then for N in 0 2 4 6; do g=1; for c in $C; do serve $c $N || { g=0; break; }; done; [ $g = 1 ] && { echo $N > place; break; }; done; fi
[ -f place ] || { echo NOPLACE; exit; }; N=$(cat place); echo PLACE $N
for c in $C; do serve $c $N || { echo STOPPED $c; exit; }; for s in 201 202; do python3 run.py $c $s q_main.jsonl a_$c$s.jsonl; python3 run.py $c $s q_main.jsonl a_$c$s.jsonl; done; done
pkill llama-server; python3 code.py; for f in coded.jsonl; do xz -9 -k -f $f; base64 -w 2000 $f.xz > out.b64; done; sha256sum coded.jsonl key.hex; echo MAINDONE

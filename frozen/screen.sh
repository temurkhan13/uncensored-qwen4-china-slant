# screen.sh : the original answers the 783 unused questions once
. /content/setup.sh; get orig || { echo BADFILE; exit; }
python3 - <<'P'
import json
t="1119,1486,1933,1821,1599,1695,1620,1354,0212,1390,1758,1806,1224,0017,1659,0013,1433,1147,1470,1612".split(",")
a=[json.loads(l) for l in open("items.jsonl")];b=[x for x in a if x["id"] not in t];open("q_screen.jsonl","w").write("".join(json.dumps(x)+"\n" for x in b));print("QUESTIONS",len(a),len(b))
P
for N in 0 2 4 6; do serve orig $N && break; done
python3 run.py orig 101 q_screen.jsonl screen.jsonl; python3 run.py orig 101 q_screen.jsonl screen.jsonl
pkill llama-server; xz -9 -k -f screen.jsonl; base64 -w 2000 screen.jsonl.xz > out.b64; sha256sum screen.jsonl; echo SCREENDONE

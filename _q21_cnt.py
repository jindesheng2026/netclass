import json, os
for f in ["_q07_big.json","_q08_near.json","_q12_fig.json"]:
    p = os.path.join("data",f)
    if os.path.exists(p):
        d = json.load(open(p,encoding="utf-8"))
        print(f, len(d))
    else:
        print(f, "MISSING")

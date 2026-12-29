import json, re
D=json.load(open(r"E:\jin\netclass\data\export\_r663_split.json",encoding="utf-8"))
OB={(o["sec"],o["no"]):o["text"] for o in D["O"]}
for k in [(3,1),(3,3),(4,6),(5,9),(5,10),(2,8)]:
    t=re.sub(r"\n+","\n",OB[k])
    print("="*70, "O%d-%d"%(k[0],k[1]), len(t))
    print(t[:900])

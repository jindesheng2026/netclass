import json, re
D=json.load(open(r"E:\jin\netclass\data\export\_r663_split.json",encoding="utf-8"))
S=D["S"]; O=D["O"]
OB={ (o["sec"],o["no"]):o["text"] for o in O }
def ans_of(t):
    t=re.sub(r"\s+","",t)
    m=re.search(r"故选[：:](\w)", t)
    if m: return m.group(1)
    m=re.search(r"故答案为[：:](.{1,40}?)(【点评】|$)", t)
    if m: return m.group(1)
    return ""
for s in S:
    k=(s["sec"],s["no"]); o=OB.get(k,"")
    a=ans_of(o)
    print("S%d-%d  ans=%-30s | %s" % (s["sec"],s["no"], a[:28], re.sub(r"\s+"," ",s["text"])[:44]))

import os
lines=[l.strip() for l in open(r"E:\jin\netclass\data\export\_wmf_list2.txt",encoding="utf-8") if l.strip()]
bad=[p for p in lines if not os.path.exists(p[:-4]+".png")]
print("缺 png",len(bad),"总",len(lines))
import random
random.seed(1)
for p in random.sample(bad,min(8,len(bad))):
    sz=os.path.getsize(p) if os.path.exists(p) else -1
    with open(p,"rb") as f: head=f.read(24)
    print(" ",os.path.basename(p),sz,"字节 头:",head[:8].hex(), repr(head[4:12]))

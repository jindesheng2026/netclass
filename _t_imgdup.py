import sqlite3, json, collections, re
db=r"E:\jin\netclass\data\app.db"
c=sqlite3.connect(db,timeout=180)
own=collections.defaultdict(list)   # img -> [(qid,rid,seq)]
rows=c.execute("select id,resource_id,seq,images from questions where images is not null and images!='[]'")
imgpat=re.compile(r"p(\d+)_x\d+_(\d+)_\d+\.png")
n=0
for qid,rid,seq,imgs in rows:
    n+=1
    try: lst=json.loads(imgs)
    except Exception: continue
    if not isinstance(lst,list): continue
    for im in lst:
        if isinstance(im,str): own[(rid,im)].append((qid,seq))
print("含图题:",n,"唯一图:",len(own))
dup={k:v for k,v in own.items() if len(v)>1}
print("被多题共享的图:",len(dup),"涉及卷:",len({k[0] for k in dup}))
# 按卷统计
pervol=collections.Counter(k[0] for k in dup)
print("Top15 卷:")
for rid,cnt in pervol.most_common(15): print(" ",rid,cnt)
# 相邻 seq 型（疑似跨页串图）
adj=0; multi_nonadj=0
for k,v in dup.items():
    seqs=sorted(s for _,s in v)
    if len(seqs)>1 and all(seqs[i+1]-seqs[i]==1 for i in range(len(seqs)-1)): adj+=1
    else: multi_nonadj+=1
print(f"共享图按 seq 相邻(疑似跨页串): {adj}  非相邻(可能合法共图/阅读理解): {multi_nonadj}")
print()
print("== 样例（26982 卷）==")
for k,v in dup.items():
    if k[0]==26982: print(k[1],v)

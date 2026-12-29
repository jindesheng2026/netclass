import sqlite3, json, collections, re
db=r"E:\jin\netclass\data\app.db"
c=sqlite3.connect(db,timeout=180)
# 1) stem 内联 IMG 引用
REF=re.compile(r"【IMG:(p\d+_x[^】]+?\.png)】")
own=collections.defaultdict(list)
tot=0; refq=0
for qid,rid,seq,stem in c.execute("select id,resource_id,seq,stem from questions where instr(stem,'【IMG:')>0"):
    refq+=1
    names=REF.findall(stem or "")
    tot+=len(names)
    for nm in names: own[(rid,nm)].append(qid)
print(f"stem 含内联图引用的题: {refq}  引用总数: {tot}")
dup={k:v for k,v in own.items() if len(set(v))>1}
print(f"同一图被多个 stem 内联引用: {len(dup)} 张, 涉及卷 {len({k[0] for k in dup})}")
# 2) 上标文件名
bad=collections.Counter()
bq=collections.Counter()
for qid,rid,stem in c.execute("select id,resource_id,stem from questions where instr(stem,'x²_')>0 or instr(stem,'x³_')>0"):
    for m in re.findall(r"【IMG:(p\d+_(x[²³])[^】]*\.png)】", stem or ""):
        bad[m[1]]+=1; bq[rid]+=1
print("命名含上标的引用:", dict(bad), " 卷数:", len(bq), " 题数:", sum(bq.values()))
print()
print("== 26982 卷全部 IMG 引用 ==")
for qid,seq,stem,imgs in c.execute("select id,seq,stem,images from questions where resource_id=26982 order by seq"):
    print(seq, qid, REF.findall(stem or ""), "| images:", imgs)

import sqlite3, json, re
c = sqlite3.connect(r"E:\jin\netclass\data\app.db", timeout=900)
c.execute("PRAGMA busy_timeout=900000")
cur = c.cursor()
# 同类判据：choice 选项数组第 4 项长度 > 前 3 项平均的 1.5 倍，或第四项重复出现 16/32 等数字
rows = cur.execute("select id,resource_id,options from questions where qtype='choice' and pickable=1 and options like '%+%'").fetchall()
print("choice with +:", len(rows))
susp = []
for qid, rid, opt in rows:
    try:
        arr = json.loads(opt)
    except Exception:
        continue
    if not isinstance(arr, list) or len(arr) != 4:
        continue
    lens = [len(x) for x in arr]
    if lens[3] > max(18, (lens[0]+lens[1]+lens[2])/3*1.8):
        susp.append((qid, rid, lens, arr))
print("suspicious D merged:", len(susp))
for s in susp[:25]:
    print("-"*30)
    print(s[0], "rid", s[1], "len", s[2])
    for x in s[3]:
        print("   ", repr(x[:70]))

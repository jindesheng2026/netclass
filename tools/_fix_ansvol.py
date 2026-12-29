# -*- coding: utf-8 -*-
import sqlite3, csv, datetime, json, os
c = sqlite3.connect(r"E:\jin\netclass\data\app.db")
rows = list(csv.DictReader(open(r"E:\jin\netclass\data\export\答案型题干_20261205.csv", encoding="utf-8-sig")))
now = datetime.datetime.now().strftime("%Y-%m-%d %H:%M")
BAD_VOL = {24754: "答案版：87% 题干缺失，仅存答案与解析", 24756: "答案版：67% 题干缺失", 31261: "答案版：84% 题干缺失"}
# 备份
bak = {}
for rid in BAD_VOL:
    qs = c.execute("select id, stem, answer, analysis, pickable from questions where resource_id=?", (rid,)).fetchall()
    bak[str(rid)] = [list(q) for q in qs]
os.makedirs(r"E:\jin\netclass\data\export\_ansvol_bak", exist_ok=True)
json.dump(bak, open(r"E:\jin\netclass\data\export\_ansvol_bak\ansvol_20261205.json", "w", encoding="utf-8"), ensure_ascii=False)

for rid, reason in BAD_VOL.items():
    c.execute("insert or replace into pool_block(rid, level, reason, added, note, active) values(?,?,?,?,?,1)",
              (rid, "C", reason, now, "D154 答案版卷"))
    c.execute("update questions set pickable=0 where resource_id=?", (rid,))
vol_q = sum(len(bak[str(r)]) for r in BAD_VOL)

# 剩余零散答案型题干：单题出池
single = [int(r["题id"]) for r in rows if int(r["卷id"]) not in BAD_VOL]
c.executemany("update questions set pickable=0 where id=?", [(q,) for q in single])
c.commit()
print("整卷出池", len(BAD_VOL), "卷，共", vol_q, "题")
print("单题出池", len(single), "题")
print("当前池内:", c.execute("select count(*) from questions where pickable=1").fetchone()[0])
json.dump(single, open(r"E:\jin\netclass\data\export\_ansvol_bak\single_ids.json", "w"), ensure_ascii=False)

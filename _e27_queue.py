# -*- coding: utf-8 -*-
import sqlite3, json, glob, re
DB = r"E:\jin\netclass\data\app.db"
con = sqlite3.connect(DB)
f = sorted(glob.glob(r"E:\jin\netclass\data\export\题干被解析占用_*.json"))[-1]
o = json.load(open(f, encoding="utf-8"))
ids = [x[0] for x in o["dead"]]
rows = con.execute("select q.id, q.resource_id, q.seq, r.name, r.path, substr(q.stem,1,40) from questions q join resources r on r.id=q.resource_id where q.id in (%s)" % ",".join(map(str, ids))).fetchall()
ANS = re.compile(r"(答案|解析|详解|教师版)")
ans, real = [], []
for r in rows:
    (ans if ANS.search((r[3] or "") + (r[4] or "")) else real).append(
        {"id": r[0], "rid": r[1], "seq": r[2], "name": r[3], "path": r[4], "stem_head": r[5]})
json.dump({"src_is_answer_file": ans, "src_is_paper": real},
          open(r"E:\jin\netclass\data\export\题干整段是解析_可重抽队列_20261215.json", "w", encoding="utf-8"), ensure_ascii=False)
print("答案文件来源", len(ans), " 真题卷来源(可重抽)", len(real))

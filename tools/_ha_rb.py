# -*- coding: utf-8 -*-
import sqlite3, json, collections, datetime
c = sqlite3.connect(r"E:\jin\netclass\data\app.db")
d = json.load(open(r"E:\jin\netclass\data\export\_ha_suspect.json"))
roll = d.get("解答/填空题为单个选项字母", [])
c.executemany("update questions set has_answer=0 where id=?", [(x,) for x in roll])
c.commit()
json.dump({"ids": roll, "ts": datetime.datetime.now().isoformat()}, open(r"E:\jin\netclass\data\export\_ha_rollback_20261205.json","w"), ensure_ascii=False)
print("回滚", len(roll))
print("池内有答案题:", c.execute("select count(*) from questions where pickable=1 and has_answer=1").fetchone()[0])
# 剩余修复题的题型分布
ok = [x for x in json.load(open(r"E:\jin\netclass\data\export\_ha_fix_20261205.json"))["ids"] if x not in set(roll)]
ph = ",".join("?"*len(ok))
rows = c.execute("select qtype, answer, length(answer) from questions where id in (%s)" % ph, ok).fetchall()
print("净修复", len(ok), "题型", collections.Counter(r[0] for r in rows))
print("答案长度<=3 的占比 %.1f%%" % (100.0*sum(1 for r in rows if r[2] <= 3)/len(rows)))

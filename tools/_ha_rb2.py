# -*- coding: utf-8 -*-
import sqlite3, json, re, collections
c = sqlite3.connect(r"E:\jin\netclass\data\app.db")
roll = set(json.load(open(r"E:\jin\netclass\data\export\_ha_rollback_20261205.json"))["ids"])
ok = [x for x in json.load(open(r"E:\jin\netclass\data\export\_ha_fix_20261205.json"))["ids"] if x not in roll]
ph = ",".join("?"*len(ok))
rows = c.execute("select id,qtype,answer from questions where id in (%s)" % ph, ok).fetchall()
add = [q for q,qt,an in rows if qt in ("solve","fill") and re.fullmatch(r"[A-Fa-f]", (an or "").strip())]
c.executemany("update questions set has_answer=0 where id=?", [(x,) for x in add]); c.commit()
prev = json.load(open(r"E:\jin\netclass\data\export\_ha_rollback_20261205.json"))
prev["ids"] = list(roll) + add
json.dump(prev, open(r"E:\jin\netclass\data\export\_ha_rollback_20261205.json","w"), ensure_ascii=False)
print("补回滚", len(add), "累计回滚", len(prev["ids"]))
print("池内有答案题:", c.execute("select count(*) from questions where pickable=1 and has_answer=1").fetchone()[0])
net = len([x for x in ok if x not in set(add)])
print("净修复", net)

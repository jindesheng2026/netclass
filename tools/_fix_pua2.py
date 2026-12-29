# -*- coding: utf-8 -*-
import sqlite3, json, collections
DB = r"E:\jin\netclass\data\app.db"
c = sqlite3.connect(DB)
MAP = {
 "\ue004":" ", "\ue5e5":" ", "\uf0d0":"∠", "\uf0b0":"°",
 "\uf8eb":"(", "\uf8ed":"(", "\uf8ec":"",
 "\uf8f6":")", "\uf8f8":")", "\uf8f7":"",
 "\uf8f1":"", "\uf8f2":"", "\uf8f3":"", "\uf8f4":"", "\uf8f5":"",
}
TR = str.maketrans(MAP)
bak = {}
rows = c.execute("select id,resource_id,stem,options,answer,analysis from questions where pickable=1").fetchall()
n = 0
for qid, rid, st, op, an, al in rows:
    blob = (st or "") + (op or "") + (an or "") + (al or "")
    if not any(ord(x) in [ord(k) for k in MAP] for x in blob):
        continue
    bak[str(qid)] = {"rid": rid, "stem": st, "options": op, "answer": an, "analysis": al}
    c.execute("update questions set stem=?, options=?, answer=?, analysis=? where id=?",
              (st.translate(TR) if st else st, op.translate(TR) if op else op,
               an.translate(TR) if an else an, al.translate(TR) if al else al, qid))
    n += 1
c.commit()
with open(r"E:\jin\netclass\data\export\_pua_bak\pua2_20261205.json", "w", encoding="utf-8") as f:
    json.dump(bak, f, ensure_ascii=False)
rows = c.execute("select id, stem, options, answer, analysis from questions where pickable=1").fetchall()
ch = collections.Counter(); q = 0
for qid, st, op, an, al in rows:
    blob = (st or "") + (op or "") + (an or "") + (al or "")
    f = [x for x in blob if 0xE000 <= ord(x) <= 0xF8FF]
    if f:
        q += 1
        for x in f: ch[x] += 1
print("第二轮替换", n, "题")
print("剩余", q, "题", len(ch), "种", [(hex(ord(k)), v) for k, v in ch.most_common(10)])

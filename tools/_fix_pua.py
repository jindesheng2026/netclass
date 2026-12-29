# -*- coding: utf-8 -*-
import sqlite3, json, os, time
DB = r"E:\jin\netclass\data\app.db"
c = sqlite3.connect(DB)
MAP = {
 "\uf020":" ","\uf02b":"+","\uf02d":"-","\uf03d":"=","\uf03c":"<","\uf03e":">",
 "\uf028":"(","\uf029":")","\uf05b":"[","\uf05d":"]","\uf07b":"{","\uf07d":"}",
 "\uf02c":",","\uf02e":".","\uf02f":"/","\uf070":"π","\uf04c":"⋯",
 "\uf0b4":"×","\uf0b8":"÷","\uf0b1":"±","\uf0a3":"≤","\uf0b3":"≥","\uf0b9":"≠",
 "\uf0bb":"≈","\uf0a5":"∞","\uf0d6":"√","\ue003":" ","\uf056":"▱",
}
TR = str.maketrans(MAP)
rows = c.execute("select id,resource_id,stem,options,answer,analysis from questions where pickable=1").fetchall()
bak = {}; n = 0
for qid, rid, st, op, an, al in rows:
    blob = (st or "") + (op or "") + (an or "") + (al or "")
    if not any(0xE000 <= ord(ch) <= 0xF8FF for ch in blob):
        continue
    bak[str(qid)] = {"rid": rid, "stem": st, "options": op, "answer": an, "analysis": al}
    c.execute("update questions set stem=?, options=?, answer=?, analysis=? where id=?",
              (st.translate(TR) if st else st, op.translate(TR) if op else op,
               an.translate(TR) if an else an, al.translate(TR) if al else al, qid))
    n += 1

# 手工修 1955267：竖排分式 + 矢量根号丢失
c.execute("update questions set stem=?, options=? where id=1955267", (
 "下列实数：-(13)/(3)，-5，-√(21)，-∛(64)，最小的是（）",
 json.dumps(["-(13)/(3)", "-5", "-√(21)", "-∛(64)"], ensure_ascii=False)))

os.makedirs(r"E:\jin\netclass\data\export\_pua_bak", exist_ok=True)
p = r"E:\jin\netclass\data\export\_pua_bak\pua_20261205.json"
with open(p, "w", encoding="utf-8") as f:
    json.dump(bak, f, ensure_ascii=False)
c.commit()
left = c.execute("select count(*) from questions where pickable=1 and (stem glob '*[\ue000-\uf8ff]*')").fetchone()[0]
print("已替换", n, "题；备份", p, os.path.getsize(p), "字节")
print("剩余仍含 PUA 的题:", left)
r = c.execute("select stem, options, answer from questions where id=1955267").fetchone()
print("\n1955267 stem:", r[0]); print("1955267 opts:", r[1])

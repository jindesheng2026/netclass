# -*- coding: utf-8 -*-
"""B 类第二批：6 条 1/2 概率题 + 1 条 1/6（逐条按解析语境核对）"""
import json, os, sqlite3, datetime
os.chdir(r"E:\jin\netclass")
c = sqlite3.connect(r"data/app.db"); c.row_factory = sqlite3.Row
fix = {1172173: "1/2", 1172195: "1/2", 1259426: "1/2", 1173331: "1/2",
       1175460: "1/2", 1175482: "1/2", 1896012: "1/6"}
ts = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
old = [dict(q) for q in c.execute("SELECT id, answer, has_answer FROM questions WHERE id IN (%s)"
                                  % ",".join(map(str, fix))).fetchall()]
json.dump(old, open(r"data\backup\分数答案截断修复2_%s.json" % ts, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
for qid, ans in fix.items():
    c.execute("UPDATE questions SET answer=?, has_answer=1 WHERE id=?", (ans, qid))
c.commit()
for qid in fix:
    q = c.execute("SELECT answer, stem FROM questions WHERE id=?", (qid,)).fetchone()
    print("#%s → %r | 题干: %s" % (qid, q["answer"], (q["stem"] or "")[-60:].replace("\n", "⏎")))
print("\nB 类处置完成：真命中 12 条（含首批 5 条），其余 21 条为误判（根号/比例/串题），未动。")

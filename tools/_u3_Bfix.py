# -*- coding: utf-8 -*-
"""B 类先修已确认 5 条，并把剩余摘要打出来"""
import json, os, sqlite3, datetime
os.chdir(r"E:\jin\netclass")
c = sqlite3.connect(r"data/app.db"); c.row_factory = sqlite3.Row
hits = json.load(open(r"data\_u3_B.json", encoding="utf-8"))

fix = {
    1165223: ("1/2x(x-1)=45", "原答案被截成整数 1，实际答案是方程 1/2x(x−1)=45"),
    1172023: ("4√2-2", "原答案被截成整数 4，实际答案是 4√2−2（根号在 PDF 里是图形）"),
    1176094: ("2/3", "原答案被截成整数 2，实际答案是 2/3"),
    1205916: ("6-3√3", "原答案被截成整数 6，实际答案是 6−3√3"),
    1155636: ("1/2", "原答案被截成整数 1，实际答案是 1/2"),
}
ts = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
old = [dict(q) for q in c.execute("SELECT id, answer, has_answer FROM questions WHERE id IN (%s)"
                                  % ",".join(map(str, fix))).fetchall()]
json.dump(old, open(r"data\backup\分数答案截断修复_%s.json" % ts, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
for qid, (ans, why) in fix.items():
    c.execute("UPDATE questions SET answer=?, has_answer=1 WHERE id=?", (ans, qid))
    print("修 #%s → %s  (%s)" % (qid, ans, why))
c.commit()

rest = [h for h in hits if h["qid"] not in fix]
print("\n剩余待判 %d 条：" % len(rest))
for h in rest:
    q = c.execute("SELECT stem, analysis FROM questions WHERE id=?", (h["qid"],)).fetchone()
    print("  #%s ans=%r 候选=%s | 题干尾: %s | 解析尾: %s"
          % (h["qid"], h["ans"], h["frac"], (q["stem"] or "")[-50:].replace("\n", "⏎"),
             (q["analysis"] or "")[-95:].replace("\n", "⏎")))

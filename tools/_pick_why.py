"""查本轮补答案的题现在能不能挑，不能的话卡在哪条规则"""
import sqlite3, csv, collections, re, sys, os
ROOT = r"E:\jin\netclass"
sys.path.insert(0, ROOT); os.chdir(ROOT)
import pick_rules
DB = os.path.join(ROOT, "data", "app.db")
c = sqlite3.connect(DB); c.row_factory = sqlite3.Row
qids = []
with open(r"E:\jin\netclass\data\export\题库体检_修复留档.csv", encoding="utf-8-sig") as f:
    for row in csv.reader(f):
        if row and row[1].startswith("回原卷补答案"):
            qids.append(int(row[0]))
ph = ",".join("?" * len(qids))
rows = c.execute("select q.id, q.qtype, q.stem, q.answer, q.pickable, q.cond_bad, q.opts_bad, q.has_answer, r.subject "
                 "from questions q join resources r on r.resource_id=r.id where q.id in (%s)" % ph, qids).fetchall() if False else \
       c.execute("select q.id, q.qtype, q.stem, q.answer, q.pickable, q.cond_bad, q.opts_bad, q.has_answer, r.subject "
                 "from questions q join resources r on q.resource_id=r.id where q.id in (%s)" % ph, qids).fetchall()
print("补答案题 %d，pickable 分布 %s" % (len(rows), collections.Counter(r["pickable"] for r in rows).most_common()))
bad = [r for r in rows if r["pickable"] == 0]
print("仍不可挑 %d" % len(bad))
why = collections.Counter()
for r in bad:
    s = r["stem"] or ""
    t = []
    if len(s.strip()) < 8: t.append("太短")
    if r["cond_bad"]: t.append("cond_bad")
    if r["opts_bad"]: t.append("opts_bad")
    if r["qtype"] == "choice" and re.sub(r"[ABCDEabcde\s]", "", r["answer"] or ""): t.append("choice答案不规范")
    if "【IMG:" in s and r["qtype"] != "solve": pass
    why["+".join(t) or "其它规则"] += 1
print(why.most_common(6))
for r in bad[:5]:
    print("  #%s %s pick0 | %s" % (r["id"], r["qtype"], (r["stem"] or "")[:70].replace("\n", "⏎")))

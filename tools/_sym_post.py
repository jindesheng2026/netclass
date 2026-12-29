# -*- coding: utf-8 -*-
"""复核：备份逐条 vs 库 + 残留统计 + #1925572 全文"""
import os, glob, json, sqlite3, collections
os.chdir(r"E:\jin\netclass")
c = sqlite3.connect(r"data/app.db"); c.row_factory = sqlite3.Row
bak = sorted(glob.glob(r"data\backup\符号修正_*.json"))[-1]
rows = json.load(open(bak, encoding="utf-8"))
bad = 0
for r in rows:
    v = c.execute("SELECT %s FROM questions WHERE id=?" % r["field"], (r["qid"],)).fetchone()[0]
    if v != r["new"]:
        bad += 1
        if bad <= 3:
            print("不一致 q%d %s" % (r["qid"], r["field"]), repr(v[:60]), "|", repr(r["new"][:60]))
print("复核", len(rows), "条，不一致", bad, "（备份 %s）" % os.path.basename(bak))

tot = collections.Counter()
for q in c.execute("SELECT stem, answer, analysis FROM questions"):
    t = (q["stem"] or "") + (q["answer"] or "") + (q["analysis"] or "")
    for ch in "¹£¥":
        n = t.count(ch)
        if n:
            tot[ch] += 1
print("残留字符数:", dict(tot))

# 前 8 个仍有 ¹ 的卷及其字体归属（应全是物理/TimesNewRoman / 化学 mol·L⁻¹）
r1 = c.execute("""SELECT q.id, q.stem, r.subject, r.id rid, r.name FROM questions q JOIN resources r ON r.id=q.resource_id
                  WHERE q.stem LIKE '%¹%' LIMIT 6""").fetchall()
print("\n仍含 ¹ 的样本:")
for x in r1:
    i = x["stem"].index("¹")
    print("  q%d %s 卷%d: …%s…" % (x["id"], x["subject"], x["rid"], x["stem"][max(0, i - 35):i + 30].replace("\n", "⏎")))

print("\n#1925572:")
q = c.execute("SELECT id, resource_id, stem, answer, analysis, qtype FROM questions WHERE id=1925572").fetchone()
print(" 卷", q["resource_id"], q["qtype"])
print(" stem:", (q["stem"] or "")[:400].replace("\n", "⏎"))
print(" answer:", (q["answer"] or "")[:200])
print(" analysis:", (q["analysis"] or "")[:300].replace("\n", "⏎"))

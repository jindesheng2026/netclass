# -*- coding: utf-8 -*-
"""A 类抽样细看 + B 类精确抽取对比"""
import json, os, re, sqlite3
os.chdir(r"E:\jin\netclass")
c = sqlite3.connect(r"data/app.db"); c.row_factory = sqlite3.Row
A = json.load(open(r"data\_u3_A.json", encoding="utf-8"))
print("=== A 类抽样 12 条完整题干/解析尾 ===")
for h in A[:12]:
    q = c.execute("SELECT stem, analysis FROM questions WHERE id=?", (h["qid"],)).fetchone()
    t = (q[h["field"]] or "")
    print("\n#%s [%s] 尾=%r  长度=%d" % (h["qid"], h["field"], h["tail"], len(t)))
    print("   " + t[-160:].replace("\n", " ⏎ "))

print("\n\n=== B 类：解析中「故答案为 a/b」与答案对比（前 10）===")
pat = re.compile(r"故答案为[：:]\s*([0-9]+)\s*/\s*([0-9]+)")
n = 0
for r in c.execute("""SELECT id, resource_id, answer, analysis FROM questions
   WHERE qtype IN ('fill','solve') AND LENGTH(TRIM(COALESCE(answer,'')))=1
     AND TRIM(answer) GLOB '[0-9]' AND analysis LIKE '%故答案为%/%'"""):
    m = pat.search(r["analysis"] or "")
    if not m:
        continue
    n += 1
    print("#%s 卷%s ans=%r 解析分数=%s/%s pick=%s" % (r["id"], r["resource_id"], r["answer"], m.group(1), m.group(2),
          c.execute("SELECT pickable FROM questions WHERE id=?", (r["id"],)).fetchone()[0]))
    if n >= 10:
        break
print("匹配「故答案为 a/b」的 %d 条（上面列出前 10）" % n)

# -*- coding: utf-8 -*-
"""答案反查明细收口：给明细补题干与库里答案，标一致性，输出最终 CSV + 抽检样本"""
import os, csv, random, sqlite3, re
os.chdir(r"E:\jin\netclass")


def nz(s):
    return re.sub(r"[\s\u3000\xa0]+", "", s or "")
c = sqlite3.connect(r"data/app.db")
src = list(csv.DictReader(open(r"data\export\答案反查_明细_raw.csv", encoding="utf-8-sig")))
print("原始明细", len(src))
out = []
for r in src:
    q = c.execute("SELECT seq, stem, answer, has_answer FROM questions WHERE id=?", (int(r["题目id"]),)).fetchone()
    if not q:
        continue
    a_from = (r["答案卷给出的答案"] or "").strip().replace("\n", " ")
    a_now = (q[2] or "").strip().replace("\n", " ")
    out.append([r["试卷rid"], r["试卷名"], r["答案卷rid"], r["答案卷名"], r["题目id"], q[0],
                (q[1] or "").replace("\n", " ")[:140], a_from, a_now,
                "一致" if nz(a_from) == nz(a_now) else "不同"])
same = sum(1 for x in out if x[9] == "一致")
print("有效", len(out), "| 一致", same, "| 不同", len(out) - same)
with open(r"data\export\答案反查_回填明细.csv", "w", encoding="utf-8-sig", newline="") as f:
    w = csv.writer(f)
    w.writerow(["试卷rid", "试卷名", "答案卷rid", "答案卷名", "题目id", "seq", "题干",
                "答案卷给出的答案", "库里现有答案", "是否一致"])
    w.writerows(out)

random.seed(11)
pick = random.sample(out, min(20, len(out)))
lines = []
for x in pick:
    lines.append("试卷 %-6s %s\n  题#%s seq%s %s\n  答案: %s"
                 % (x[0], (x[1] or "")[:42], x[4], x[5], (x[6] or "")[:100], (x[8] or "")[:100]))
open(r"data\_rev_qc.txt", "w", encoding="utf-8").write("\n\n".join(lines))

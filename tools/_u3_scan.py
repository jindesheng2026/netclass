# -*- coding: utf-8 -*-
"""三题同类全库扫描：A 尾部粘他题数字碎片 / B 分数答案被截成整数 / C 解析只剩点评"""
import os, re, json, sqlite3
os.chdir(r"E:\jin\netclass")
c = sqlite3.connect(r"data/app.db"); c.row_factory = sqlite3.Row

# A：末行只有 1~3 个孤立数字（形如「1 3」「2 2」），且该行不含中文
A = re.compile(r"(?:^|\n|\r)\s*(\d\s+){1,3}\d\s*$")
rows = c.execute("SELECT id, resource_id, stem, analysis FROM questions WHERE id IN (1258604,1780070,1933220) OR 1=1").fetchall()
cntA = []
for r in rows:
    for f in ("stem", "analysis"):
        t = r[f] or ""
        m = A.search(t)
        if m:
            cntA.append({"qid": r["id"], "rid": r["resource_id"], "field": f, "tail": m.group(0).strip()})
            break
print("A 末尾孤立数字行：%d 题 / %d 卷" % (len(cntA), len({x['rid'] for x in cntA})))
# 只要「行首是数字、行里只有数字和空格」且整行长度 <= 6
A2 = [x for x in cntA if len(x["tail"]) <= 6]
print("   其中末行长度<=6（更像碎片）：%d 题" % len(A2))

# B：填空答案纯整数，但解析里「故答案为：」后出现分数形式 a/b 或两个数字
B = re.compile(r"故答案为[：:]\s*(\d+)\s*/\s*(\d+)")
cntB = []
for r in c.execute("SELECT id, resource_id, answer, analysis FROM questions WHERE qtype='fill' AND LENGTH(TRIM(COALESCE(answer,'')))=1").fetchall():
    pass
print("\nB 待定（需按卷再验）")

# C：解析非空但没有分析/解答，只有点评或考点
Cq = c.execute("""
 SELECT COUNT(*) FROM questions
 WHERE COALESCE(analysis,'')<>'' AND LENGTH(analysis)>=6
   AND (analysis LIKE '%【点评】%' OR analysis LIKE '%【考点】%')
   AND analysis NOT LIKE '%【分析】%' AND analysis NOT LIKE '%【解答】%'
   AND analysis NOT LIKE '%【详解】%' AND analysis NOT LIKE '%解：%' AND analysis NOT LIKE '%解;%'
""").fetchone()[0]
print("C 解析只剩点评/考点（无分析解答）：%d 题" % Cq)

json.dump(cntA, open(r"data\_u3_A.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
for x in A2[:10]:
    print("   A 样例 #%s %s 尾=%r" % (x["qid"], x["field"], x["tail"]))

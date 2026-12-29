# -*- coding: utf-8 -*-
"""三题同类全库扫描（轻量版）：A 尾部纯数字碎片 / B 分数答案被截成整数 / C 解析只剩点评"""
import os, re, json, sqlite3, time
os.chdir(r"E:\jin\netclass")
c = sqlite3.connect(r"data/app.db"); c.row_factory = sqlite3.Row

# ---- A：末行只有 1~3 个数字（无中文），长度 <= 8
A = re.compile(r"(?:^|\n|\r)\s*\d+(?:\s+\d+){0,2}\s*$")
print("A 扫描中…"); t0 = time.time()
hits = []
cur = c.execute("SELECT id, resource_id, stem, analysis FROM questions")
n = 0
while True:
    chunk = cur.fetchmany(20000)
    if not chunk:
        break
    for r in chunk:
        n += 1
        for f in ("stem", "analysis"):
            t = r[f] or ""
            if len(t) < 3 or "\n" not in t:
                if f == "stem":
                    continue
            m = A.search(t)
            if m and len(m.group(0).strip()) <= 8 and not re.search(r"[\u4e00-\u9fa5A-Za-z]", m.group(0)):
                hits.append({"qid": r["id"], "rid": r["resource_id"], "field": f,
                             "tail": m.group(0).strip().replace("\n", " ") })
                break
print("A 末行纯数字碎片：%d 题 / %d 卷（扫描 %d 行，%.1fs）"
      % (len(hits), len({h['rid'] for h in hits}), n, time.time() - t0))
json.dump(hits, open(r"data\_u3_A.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
for h in hits[:8]:
    print("   #%s %s 尾=%r" % (h["qid"], h["field"], h["tail"]))

# ---- B：填空答案纯整数(<=2位)，解析里「故答案为：x/y」
B = c.execute("""SELECT COUNT(*) FROM questions
   WHERE qtype IN ('fill','solve') AND LENGTH(TRIM(COALESCE(answer,'')))=1
     AND TRIM(answer) GLOB '[0-9]'
     AND analysis LIKE '%故答案为%/%'""").fetchone()[0]
B2 = c.execute("""SELECT COUNT(*) FROM questions
   WHERE qtype IN ('fill','solve') AND LENGTH(TRIM(COALESCE(answer,'')))=1
     AND TRIM(answer) GLOB '[0-9]'
     AND analysis LIKE '%故答案为%/%'
     AND pickable=1""").fetchone()[0]
print("\nB 答案单个数字但解析给出分数：%d 题（在池 %d）" % (B, B2))
for r in c.execute("""SELECT id, resource_id, answer, substr(analysis,1,90) a FROM questions
   WHERE qtype IN ('fill','solve') AND LENGTH(TRIM(COALESCE(answer,'')))=1
     AND TRIM(answer) GLOB '[0-9]' AND analysis LIKE '%故答案为%/%' LIMIT 5"""):
    print("   #%s 卷%s ans=%r %s" % (r["id"], r["resource_id"], r["answer"], (r["a"] or "").replace("\n", " ")[:80]))

# ---- C：解析非空、只有点评/考点
C = c.execute("""SELECT COUNT(*) FROM questions
   WHERE COALESCE(analysis,'')<>'' AND LENGTH(analysis)>=6
     AND (analysis LIKE '%【点评】%' OR analysis LIKE '%【考点】%')
     AND analysis NOT LIKE '%【分析】%' AND analysis NOT LIKE '%【解答】%'
     AND analysis NOT LIKE '%【详解】%' AND analysis NOT LIKE '%解：%'""").fetchone()[0]
C1 = c.execute("""SELECT COUNT(*) FROM questions
   WHERE pickable=1 AND COALESCE(analysis,'')<>'' AND LENGTH(analysis)>=6
     AND (analysis LIKE '%【点评】%' OR analysis LIKE '%【考点】%')
     AND analysis NOT LIKE '%【分析】%' AND analysis NOT LIKE '%【解答】%'
     AND analysis NOT LIKE '%【详解】%' AND analysis NOT LIKE '%解：%'""").fetchone()[0]
print("\nC 解析只剩点评/考点：%d 题（在池 %d）" % (C, C1))

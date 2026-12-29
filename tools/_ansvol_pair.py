# -*- coding: utf-8 -*-
"""答案卷配对扫描 v2：加学科硬约束、排除答案卷进学生池、短键淘汰。只读。
输出 data\export\答案卷配对_候选.csv
"""
import sqlite3, sys, os, re, csv, unicodedata
sys.stdout.reconfigure(encoding="utf-8")
os.chdir(r"E:\jin\netclass")
c = sqlite3.connect(r"data\app.db")
c.row_factory = sqlite3.Row

SUBJ = ["物理", "化学", "数学", "语文", "英语", "生物", "地理", "历史", "道法", "政治", "科学", "信息"]
NOISE = ["全解全析", "参考答案与解析", "答案与解析", "答案及解析", "参考答案", "答案解析",
         "含答案", "有答案", "教师版", "学生版", "原卷版", "解析版", "答案", "解析", "全解",
         "试卷", "试题", "测试卷", "测试题", "练习卷", "练习题", "练习题", "卷", "题"]


def norm(name):
    s = os.path.splitext(name)[0]
    s = unicodedata.normalize("NFKC", s)
    s = re.sub(r"[（(\[【].*?[)）\]】]", "", s)   # 去括注（学科/答案标记都在里面）
    for w in NOISE:
        s = s.replace(w, "")
    for w in SUBJ:
        s = s.replace(w, "")
    s = re.sub(r"[\s_\-—·.、,，+＋]", "", s)
    s = re.sub(r"\d{4}学?年?", "", s)
    return s


def subject_of(name):
    s = unicodedata.normalize("NFKC", name)
    for w in SUBJ:
        if w in s:
            return w
    return None


ans = c.execute("""
  SELECT id,name,subject,question_count,answer_count FROM resources
  WHERE (name LIKE '%答案%' OR name LIKE '%解析版%' OR name LIKE '%全解%')
    AND parse_status IN ('parsed','noanswer') AND question_count<=5
""").fetchall()
print("答案卷候选:", len(ans))

main = c.execute("""
  WITH na AS (SELECT resource_id rid, COUNT(*) n FROM questions WHERE has_answer=0 GROUP BY resource_id)
  SELECT r.id,r.name,r.subject,r.question_count,r.answer_count,COALESCE(na.n,0) nog
  FROM resources r LEFT JOIN na ON na.rid=r.id
  WHERE r.parse_status IN ('parsed','noanswer','failed') AND r.question_count>=8
    AND r.name NOT LIKE '%答案%' AND r.name NOT LIKE '%解析版%' AND r.name NOT LIKE '%全解%'
""").fetchall()
idx = {}
for m in main:
    k = norm(m["name"])
    if len(k) >= 10:
        idx.setdefault(k, []).append(m)
print("学生卷池:", len(main), "可用键:", len(idx))

rows, skip_short, skip_subj = [], 0, 0
for a in ans:
    k = norm(a["name"])
    if len(k) < 10:
        skip_short += 1
        continue
    sa = subject_of(a["name"]) or a["subject"]
    cands = [m for m in idx.get(k, []) if m["id"] != a["id"]]
    if sa:
        cands = [m for m in cands if (subject_of(m["name"]) or m["subject"]) == sa]
    if not cands:
        continue
    best = max(cands, key=lambda m: m["question_count"])
    if best["nog"] <= 0:
        continue
    rows.append([a["id"], a["name"][:60], sa, a["answer_count"],
                 best["id"], best["name"][:60], best["question_count"], best["nog"], best["answer_count"]])

out = r"data\export\答案卷配对_候选.csv"
with open(out, "w", encoding="utf-8-sig", newline="") as f:
    w = csv.writer(f)
    w.writerow(["ans_rid", "ans_name", "subject", "ans_ans_count",
                "std_rid", "std_name", "std_q", "std_noanswer", "std_ans"])
    w.writerows(rows)
print("键太短淘汰:", skip_short)
print("配对成功:", len(rows), "| 预计可补上限:", sum(r[7] for r in rows),
      "| 其中学生卷答案全空的卷数:", sum(1 for r in rows if r[8] == 0))
for r in rows[:12]:
    print(" ", r[0], r[1][:34], "->", r[4], r[5][:34], "题", r[6], "无答案", r[7])

# -*- coding: utf-8 -*-
"""答案卷 → 试卷 反向配对 v3：池子扩到全库含「答案/解析」卷（不限题数），只读。
输出 data\export\答案反查_配对候选.csv
"""
import sqlite3, os, re, csv, unicodedata
os.chdir(r"E:\jin\netclass")
c = sqlite3.connect(r"data/app.db")
c.row_factory = sqlite3.Row

SUBJ = ["物理", "化学", "数学", "语文", "英语", "生物", "地理", "历史", "道法", "政治", "科学", "信息"]
NOISE = ["全解全析", "参考答案与解析", "答案与解析", "答案及解析", "参考答案", "答案解析",
         "含答案", "有答案", "教师版", "学生版", "原卷版", "解析版", "答案", "解析", "全解",
         "试卷", "试题", "测试卷", "测试题", "练习卷", "练习题", "卷", "题"]


def norm(name):
    s = os.path.splitext(name)[0]
    s = unicodedata.normalize("NFKC", s)
    s = re.sub(r"[（(\[【].*?[)）\]】]", "", s)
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
  WHERE dup_of IS NULL AND COALESCE(parse_status,'')<>'notpaper'
    AND (name LIKE '%答案%' OR name LIKE '%解析版%' OR name LIKE '%全解%')
""").fetchall()
print("答案卷候选:", len(ans), flush=True)

na = dict(c.execute("SELECT resource_id, COUNT(*) FROM questions WHERE has_answer=0 GROUP BY resource_id").fetchall())
main = c.execute("""
  SELECT id,name,subject,question_count,answer_count FROM resources
  WHERE parse_status IN ('parsed','noanswer','failed') AND question_count>=3
    AND dup_of IS NULL AND COALESCE(parse_status,'')<>'notpaper'
    AND name NOT LIKE '%答案%' AND name NOT LIKE '%解析版%' AND name NOT LIKE '%全解%'
""").fetchall()
idx = {}
for m in main:
    k = norm(m["name"])
    if len(k) >= 8:
        idx.setdefault(k, []).append(m)
print("学生卷池:", len(main), "可用键:", len(idx), flush=True)

rows = []
skip_short = skip_subj = skip_full = 0
for a in ans:
    k = norm(a["name"])
    if len(k) < 8:
        skip_short += 1
        continue
    sa = subject_of(a["name"]) or a["subject"]
    cands = [m for m in idx.get(k, []) if m["id"] != a["id"]]
    if sa:
        cands = [m for m in cands if (subject_of(m["name"]) or m["subject"]) == sa]
    if not cands:
        skip_subj += 1
        continue
    cands.sort(key=lambda m: -na.get(m["id"], 0))
    best = cands[0]
    nog = na.get(best["id"], 0)
    if nog <= 0:
        skip_full += 1
        continue
    rows.append([a["id"], a["name"][:70], sa, a["question_count"], a["answer_count"],
                 best["id"], best["name"][:70], best["question_count"], nog, best["answer_count"]])

rows.sort(key=lambda r: -r[8])
with open(r"data\export\答案反查_配对候选.csv", "w", encoding="utf-8-sig", newline="") as f:
    w = csv.writer(f)
    w.writerow(["ans_rid", "ans_name", "subject", "ans_q", "ans_ans", "std_rid", "std_name",
                "std_q", "std_noanswer", "std_ans"])
    w.writerows(rows)
print("键太短", skip_short, "| 无同学科同名卷", skip_subj, "| 学生卷已全带答", skip_full)
print("配对成功", len(rows), "对 | 可补题上限", sum(r[8] for r in rows))
for r in rows[:15]:
    print("  ans %-7s %-40s -> std %-7s %-40s 无答 %d" % (r[0], r[1][:40], r[5], r[6][:40], r[8]))

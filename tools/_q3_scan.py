import os, sys, re, json, sqlite3
os.chdir(r"E:\jin\netclass")
c = sqlite3.connect(r"data/app.db"); c.row_factory = sqlite3.Row
rows = c.execute("SELECT id, resource_id, stem, options, answer, analysis, qtype, pickable FROM questions").fetchall()
print("总题:", len(rows))

# 1) 答案 = 题干（整段复制）
eq_stem = []
for r in rows:
    a = (r["answer"] or "").strip()
    s = (r["stem"] or "").strip()
    if len(a) >= 20 and (a == s or (len(s) >= 20 and a.startswith(s[:40]) and a[:40] == s[:40] and abs(len(a) - len(s)) < 12)):
        eq_stem.append((r["id"], r["resource_id"], r["pickable"], a[:40].replace("\n", " ")))

# 2) 解析整段重复两遍
dup = []
for r in rows:
    a = re.sub(r"\s+", "", (r["analysis"] or ""))
    if len(a) < 80:
        continue
    h = len(a) // 2
    if a[:h] == a[h:] or (len(a) % 2 == 0 and a[:h] == a[h:]):
        dup.append((r["id"], r["resource_id"], r["pickable"], len(a)))
    else:
        # 允许中间有分隔：前 40% 与后 40% 完全一致
        n = len(a) // 2
        if a[:n - 20] == a[n:n + n - 20]:
            dup.append((r["id"], r["resource_id"], r["pickable"], len(a)))

# 3) 选项里根号丢失（数字 = ±数字）
sq = []
pat = re.compile(r"(?<![√\w])\d+\s*=\s*±\d+")
for r in rows:
    if not r["options"] or r["options"] == "[]":
        continue
    try:
        opts = json.loads(r["options"])
    except Exception:
        continue
    if any(pat.search(o or "") for o in opts):
        sq.append((r["id"], r["resource_id"], r["pickable"], " / ".join((o or "")[:24] for o in opts)))

def rep(name, lst):
    print("\n== %s: %d 题 / %d 卷（在池 %d）" % (name, len(lst), len(set(x[1] for x in lst)), sum(1 for x in lst if x[2] == 1)))
    for x in lst[:15]:
        print("  #%s 卷%s 池%d | %s" % (x[0], x[1], x[2], x[3]))

rep("答案=题干", eq_stem)
rep("解析重复两遍", dup)
rep("选项根号丢失", sq)
json.dump({"eq_stem": [x[0] for x in eq_stem], "dup": [x[0] for x in dup], "sqrt": [x[0] for x in sq]},
          open(r"data/_q3_scan.json", "w", encoding="utf-8"), ensure_ascii=False)
print("\n保存 data/_q3_scan.json")

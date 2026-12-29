import os, sys, re, json, sqlite3
os.chdir(r"E:\jin\netclass")
c = sqlite3.connect(r"data/app.db"); c.row_factory = sqlite3.Row
IMG = re.compile(r"【IMG:[^】]+】")
rows = c.execute("SELECT id, resource_id, stem, analysis, answer, qtype, pickable FROM questions").fetchall()
print("总题:", len(rows))

# A 题干截断在「如下：」，解答过程落到解析
A = []
for r in rows:
    s = (r["stem"] or "").strip()
    a = r["analysis"] or ""
    if len(s) <= 90 and re.search(r"(如下|解法如下|过程如下)\s*[:：]?\s*$", s) and re.search(r"[①②③④]", a):
        A.append((r["id"], r["resource_id"], r["pickable"], s.replace("\n", " ")[:50]))

# B 解析几乎全是碎片图（图 ≥8 张、去图后文字 <80 字）
B = []
for r in rows:
    a = r["analysis"] or ""
    n = len(IMG.findall(a))
    if n >= 8:
        plain = IMG.sub("", a).strip()
        plain = re.sub(r"[\s　]", "", plain)
        if len(plain) < 80:
            B.append((r["id"], r["resource_id"], r["pickable"], n, len(plain)))

def rep(name, lst):
    print("\n== %s: %d 题 / %d 卷（在池 %d）" % (name, len(lst), len(set(x[1] for x in lst)), sum(1 for x in lst if x[2] == 1)))
    for x in lst[:12]:
        print("  #%s 卷%s 池%d | %s" % (x[0], x[1], x[2], " | ".join(str(y) for y in x[3:])))

rep("A 题干截断在「如下：」", A)
rep("B 解析几乎全是碎片图", B)
json.dump({"omit_stem": [x[0] for x in A], "img_analysis": [x[0] for x in B]},
          open(r"data/_q2_scan.json", "w", encoding="utf-8"), ensure_ascii=False)
print("\n保存 data/_q2_scan.json")

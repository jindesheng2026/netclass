# -*- coding: utf-8 -*-
import sqlite3, os, csv, re, ast
ROOT = r"E:\jin\netclass"
DB = os.path.join(ROOT, "data", "app.db")
con = sqlite3.connect("file:%s?mode=ro" % DB, uri=True)
con.row_factory = sqlite3.Row
rows = []
with open(os.path.join(ROOT, "data", "export", "d516_fix_stemans.csv"), encoding="utf-8-sig") as f:
    for r in csv.DictReader(f):
        rows.append(r)
fix = [r for r in rows if r["sev"] == "0"]

# 残片尾：结尾运算符(含全角减号) / 左括号 / 逗号 / 或；或纯化学/字母残片结尾
frag = re.compile(u'[+\\-－−﹣×÷=≤≥＜＞(（,，/或]$')
# 答案里含未闭合括号（左括号数 != 右括号数）
def paren_bad(a):
    return a.count(u'(') + a.count(u'（') != a.count(u')') + a.count(u'）')

bad = []
for r in fix:
    qid = int(r["qid"])
    db = con.execute("SELECT stem,answer FROM questions WHERE id=?", (qid,)).fetchone()
    ans = (db["answer"] or "").strip()
    na = re.sub(u'\\s+', u'', ans)
    tags = []
    if frag.search(na): tags.append("残片尾运符")
    if paren_bad(na): tags.append("括号未闭")
    if re.search(u'[A-Za-z]$', na) and not re.search(u'[）)°%]$', na) and len(na) <= 14:
        tags.append("字母残片尾")
    if tags:
        bad.append((qid, tags, ans[:28], (db["stem"] or "")[:40]))
print("残片候选:", len(bad), "/", len(fix))
for b in bad:
    print(" #", b[0], b[1], "ans:", b[2], "| 题干:", b[3])
con.close()

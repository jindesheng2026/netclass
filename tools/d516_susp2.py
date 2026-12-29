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

shell = re.compile(u'^[\\s\\(（]*[1-9][\\)）][\\s\\n\\(（]*[1-9]?[\\)）]?\\s*$')  # (1)(2) 空壳
tail_op = re.compile(u'[\\+\\-－×÷=≤≥＜＞（(，,、/]$')  # 结尾运算符/左括号/逗号
bad, shell_n, op_n = [], [], []
for r in fix:
    qid = int(r["qid"])
    db = con.execute("SELECT answer FROM questions WHERE id=?", (qid,)).fetchone()
    ans = (db["answer"] or "").strip()
    tag = []
    if shell.match(ans): tag.append("空壳")
    if tail_op.search(ans) and not re.search(u'[0-9）)。°%）]$', ans): tag.append("残片尾")
    if tag:
        bad.append((qid, tag, ans[:26]))
print("剔除候选:", len(bad), "/", len(fix))
for b in bad:
    print(" #", b[0], b[1], "ans:", b[2])
con.close()

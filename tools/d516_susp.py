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

# 可疑模式：答案空壳 / 残片尾
shell = re.compile(u'^[\\s\\(（]?[1-9][\\)）]?[\\s\\n（(]?[1-9]?[\\)）]?\\s*$')
tail_bad = re.compile(u'[\\+\\-－×÷=≤≥＜＞（(，,、/≤≥\\-]$')
susp = []
for r in fix:
    qid = int(r["qid"])
    db = con.execute("SELECT stem,answer,options,analysis,qtype FROM questions WHERE id=?", (qid,)).fetchone()
    ans = (db["answer"] or "").strip()
    patch = ast.literal_eval(r["patch"]) if r["patch"] else {}
    new_stem = patch.get("stem", db["stem"])
    flat = re.sub(u'\\s+', u'', new_stem)
    reasons = []
    if shell.match(ans): reasons.append("答案空壳(1)(2)")
    if tail_bad.search(ans) and not re.search(u'[0-9）)。°%]$', ans): reasons.append("答案残片尾")
    if len(flat) < 12: reasons.append("题干偏短")
    if reasons:
        susp.append((qid, db["qtype"], reasons, ans[:24], new_stem[:50], bool((db["analysis"] or "").strip()), bool((db["options"] or "").strip())))

print("可疑总数:", len(susp), "/", len(fix))
for s in susp:
    print("\n#", s[0], s[1], s[2], "| ans:", s[3])
    print("   新题干:", s[4], "| 解析:", s[5], "选项:", s[6])
con.close()

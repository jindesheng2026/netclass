# -*- coding: utf-8 -*-
import sqlite3, csv, glob, os, collections
ROOT = r"E:\jin\netclass"; EXP = os.path.join(ROOT, "data", "export")
con = sqlite3.connect("file:%s/data/app.db?mode=ro" % ROOT, uri=True)
def load(pat):
    cs = [x for x in glob.glob(os.path.join(EXP, pat)) if not any(k in x for k in ("keep","final","bak"))]
    return list(csv.DictReader(open(sorted(cs)[-1], encoding="utf-8-sig")))
fix = load("outside_fix_20*.csv"); del_ = load("outside_del_20*.csv")
emb = [r for r in fix if r["kind"]=="FIX_EMBED"]
print("== FIX_EMBED", len(emb), "剥回预览（题干尾部应剥去答案值）")
for r in emb:
    x = con.execute("SELECT stem,answer,analysis FROM questions WHERE id=?", (r["qid"],)).fetchone()
    print("  %s 题干:%s | 答案:%s | 解析%d字" % (r["qid"], repr(x[0][:62]), repr(x[1][:18]), len(x[2] or "")))
de = [r for r in del_ if r["kind"]=="DEL_EMBED_BARE"]
print("\n== DEL_EMBED_BARE", len(de), "真坏复核")
for r in de:
    x = con.execute("SELECT qtype,stem,answer,analysis FROM questions WHERE id=?", (r["qid"],)).fetchone()
    print("  %s %s 题干:%s | 答案:%s" % (r["qid"], x[0], repr(x[1][:58]), repr(x[2][:16])))
con.close()

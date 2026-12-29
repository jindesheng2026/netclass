# -*- coding: utf-8 -*-
"""看卷正文首段与选项/答案特征（应对整篇一行）"""
import os, sys, re
ROOT = r"E:\jin\netclass"
os.chdir(ROOT); sys.path.insert(0, ROOT)
import db, textkit
OPT = re.compile(r"[ABCD]\s*[．.、]")
PAIR = re.compile(r"(?<!\d)(\d{1,3})\s*[．.、]\s*([ABCD√×✓]|正确|错误)")
out = []
for rid in sys.argv[1:]:
    rid = int(rid)
    r = dict(db.q1("SELECT path,name,ext FROM resources WHERE id=?", (rid,)))
    lines = [x if isinstance(x, str) else "".join(map(str, x)) for x in textkit.extract_text_lines(r["path"], r["ext"])]
    L = [l.strip() for l in lines if l and l.strip()]
    txt = "\n".join(L)
    n_opt = len(OPT.findall(txt))
    n_pair = len(PAIR.findall(txt))
    out.append("卷 %s | %s\n  字数 %d 行 %d 选项标记 %d 题号-短答对 %d\n  首 260 字: %s\n"
               % (rid, (r["name"] or "")[:56], len(txt), len(L), n_opt, n_pair, txt[:260].replace("\n", " ⏎ ")))
open(r"data\_re_peek.txt", "w", encoding="utf-8").write("\n".join(out))

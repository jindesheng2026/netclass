# -*- coding: utf-8 -*-
"""T20 修后体检：IMG 指向的文件是否都在盘上 + 抽 3 题跑 render_q"""
import sys, os, re
sys.path.insert(0, r"E:\jin\netclass")
import db

IMG = re.compile(r"【IMG:([^】]+)】")
rows = db.qall("select id,resource_id,stem from _qc_T20_bak")
notin = re.compile(r"【IMG:([^】]+)】")
ok = miss = 0
samples = []
for r in rows:
    for f in notin.findall(r["stem"] or ""):
        p = os.path.join(r"E:\jin\netclass\data\media", str(r["resource_id"]), os.path.basename(f))
        if os.path.exists(p):
            ok += 1
            if len(samples) < 3 and r["id"]:
                samples.append((r["id"], r["resource_id"], f))
        else:
            miss += 1
print("图在盘 %d / 缺 %d" % (ok, miss))

import app
with app.app.test_request_context('/'):
    for qid, rid, f in samples:
        row = db.q1("select stem from questions where id=?", (qid,))
        h = app.render_q(row["stem"], rid, opt=False)
        print("\n#%s rid=%s 图=%s" % (qid, rid, f))
        print("  含 <img:", "img" in h.lower(), "| 图缺失标记:", "缺失" in h or "bad" in h)
        print("  ", h[-160:].replace("\n", " "))

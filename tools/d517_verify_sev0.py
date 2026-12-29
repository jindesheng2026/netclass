# -*- coding: utf-8 -*-
import sqlite3, sys, os, random
sys.path.insert(0, r"E:\jin\netclass")
import qa
con = sqlite3.connect(r"file:E:\jin\netclass\data\app.db?mode=ro", uri=True)
con.row_factory = sqlite3.Row
rows = con.execute("SELECT qid FROM quality_flags WHERE flag='stem_has_ans' AND sev=0 AND active=1").fetchall()
random.seed(5)
samp = random.sample([x["qid"] for x in rows], 20)
still = []
for qid in samp:
    r = con.execute("SELECT * FROM questions WHERE id=?", (qid,)).fetchone()
    if not r: continue
    d = {k: r[k] for k in r.keys()}
    d["_subject"] = ""
    hits = [f for f, s, det in qa.check_q(d) if f == "stem_has_ans"]
    # 现判 sev 级别
    sev = None
    for f, s, det in qa.check_q(d):
        if f == "stem_has_ans":
            sev = det.get("sev", s) if isinstance(det, dict) else s
    flag = "STILL sev=%s" % sev if sev is not None else "clean"
    if sev == 0: still.append(qid)
    print("#%d %s | ans=%s" % (qid, flag, repr((r["answer"] or "")[:24])))
    print("    stem:", repr((r["stem"] or "").replace("\n", " ")[:60]))
print("\n抽样", len(samp), "现仍判 sev0:", still)
con.close()

# -*- coding: utf-8 -*-
"""D517：捞在池 stem_has_ans sev0 候选，回库重读原文复核（dry，不写库）。"""
import sqlite3, os, sys
sys.path.insert(0, r"E:\jin\netclass")
import qa

ROOT = r"E:\jin\netclass"; DB = os.path.join(ROOT, "data", "app.db")
con = sqlite3.connect("file:%s?mode=ro" % DB, uri=True)
con.row_factory = sqlite3.Row
smap = qa._subject_map(con)

picks = []
for r in con.execute("SELECT id,resource_id,seq,stem,qtype,answer,analysis,options,has_answer FROM questions WHERE pickable=1"):
    d = {k: r[k] for k in r.keys()}
    d["_subject"] = smap.get(d["resource_id"], "")
    for flag, sev, det in qa.check_q(d):
        if isinstance(det, dict):
            sev = det.get("sev", sev)
            if flag == "stem_has_ans" and sev == 0:
                picks.append((r["id"], d["qtype"], det, d))
con.close()

print("sev0 候选", len(picks))
for qid, qtype, det, d in picks:
    print("=" * 90)
    print(f"#{qid}  qtype={qtype}  has_answer={d['has_answer']}  subject={d['_subject']}")
    print("DETAIL:", det.get("detail", ""))
    print("PATCH :", det.get("patch"))
    print("STEM  :", repr(d["stem"]))
    print("ANSWER:", repr(d["answer"]))
    print("ANAL  :", repr((d["analysis"] or "")[:120]))
    print("OPTS  :", repr((d["options"] or "")[:120]))

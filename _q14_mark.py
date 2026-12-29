# -*- coding: utf-8 -*-
u"""Q14 missing_script 存量标记：全库扫一遍，把 Finding 写进 quality_flags（warn 级）。

只标记、不改题干、不动 txt_bad（那是组卷出池闸）。/qc/review 与 qa.report 能直接看到。

用法：python _q14_mark.py [--apply]
"""
import argparse
import sqlite3
import sys

sys.stdout.reconfigure(encoding='utf-8')
sys.path.insert(0, r"E:\jin\netclass")
import qa

DB = r"E:\jin\netclass\data\app.db"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--apply', action='store_true')
    a = ap.parse_args()
    conn = sqlite3.connect(DB)
    conn.row_factory = sqlite3.Row
    qa.ensure_table(conn)
    rows = conn.execute("""SELECT q.id, q.resource_id, q.stem, q.qtype, q.options, q.answer,
                                  q.analysis, r.subject subject
                           FROM questions q JOIN resources r ON r.id=q.resource_id
                           WHERE q.pickable=1 AND length(q.stem)>12""").fetchall()
    findings = []
    for r in rows:
        q = dict(r)
        q['_subject'] = r['subject'] or ''
        d = qa.c_missing_script(q, {})
        if not d:
            continue
        findings.append({"qid": q['id'], "rid": q['resource_id'], "flag": "missing_script",
                         "sev": d["sev"], "detail": d["detail"], "patch": None})
    print(u"命中 %d 题（扫描 %d）" % (len(findings), len(rows)))
    if not a.apply:
        print(u"（dry run）")
        return
    n = qa.save(conn, findings, source="scan-q14")
    conn.commit()
    print(u"已写 quality_flags %d 条" % n)


if __name__ == '__main__':
    main()

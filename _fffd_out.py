# -*- coding: utf-8 -*-
u"""含 U+FFFD 的题出池：这批 187 卷的 PDF 公式是矢量图形，重抽后更碎（实测 69% 变差），
整卷重切不可行；学生看到的 ▯ 也没法直接做题。按 Q04 判据置 pickable=0 + 打标记，
不进组卷，但保留全部字段可回滚。

用法：python _fffd_out.py [--apply]
"""
import argparse
import csv
import sqlite3
import sys
import time

sys.stdout.reconfigure(encoding='utf-8')
DB = r"E:\jin\netclass\data\app.db"
LEDGER = r"E:\jin\netclass\data\export\FFFD出池清单_20261212.csv"
FFFD = chr(65533)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--apply', action='store_true')
    a = ap.parse_args()
    c = sqlite3.connect(DB)
    c.row_factory = sqlite3.Row
    rows = c.execute("""SELECT q.id,q.resource_id,q.seq,q.qtype,q.stem,
                               (q.answer IS NOT NULL AND TRIM(q.answer) NOT IN ('','[]')) has_ans,
                               r.name,r.ext,r.subject
                        FROM questions q JOIN resources r ON r.id=q.resource_id
                        WHERE instr(q.stem,?)>0 ORDER BY q.resource_id,q.seq""", (FFFD,)).fetchall()
    inpool = [r for r in rows if True]
    print(u"含 FFFD 题 %d（卷 %d）" % (len(rows), len({r['resource_id'] for r in rows})))
    with open(LEDGER, 'w', newline='', encoding='utf-8-sig') as f:
        w = csv.writer(f)
        w.writerow([u"题ID", u"卷ID", u"卷名", u"来源", u"学科", u"题号", u"题型", u"有答案", u"题干（▯ 处用 ◆ 标出）"])
        for r in rows:
            w.writerow([r['id'], r['resource_id'], (r['name'] or '')[:50], (r['ext'] or '').lstrip('.'),
                        (r['subject'] or '')[:6], r['seq'], r['qtype'], r['has_ans'],
                        (r['stem'] or '')[:160].replace('\n', ' ').replace(FFFD, u'◆')])
    print(u"清单 -> %s" % LEDGER)

    if not a.apply:
        print(u"（dry run）")
        return
    at = time.strftime('%Y-%m-%d %H:%M:%S')
    c.execute("CREATE TABLE IF NOT EXISTS _fffd_out_bak(qid INTEGER PRIMARY KEY, rid INTEGER,"
              " old_pickable INTEGER, old_txt_reason TEXT, at TEXT)")
    c.executemany("INSERT OR REPLACE INTO _fffd_out_bak(qid,rid,old_pickable,old_txt_reason,at) "
                  "SELECT id, resource_id, pickable, txt_reason, ? FROM questions "
                  "WHERE instr(stem,?)>0", [(at, FFFD)])
    n = c.execute("UPDATE questions SET pickable=0, txt_reason='fffd_unfixable' "
                  "WHERE instr(stem,?)>0", (FFFD,)).rowcount
    c.commit()
    print(u"已出池 %d 题（_fffd_out_bak 可回滚）" % n)
    print(u"在池剩 %d" % c.execute("SELECT COUNT(*) FROM questions WHERE pickable=1").fetchone()[0])


if __name__ == '__main__':
    main()

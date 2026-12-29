# -*- coding: utf-8 -*-
"""存量在池题按 flag 分流出池：已查明的问题不应留在池里。

口径：
  出池 —— 全部 active=1 的 flag 命中的在池题
  例外 —— stem_long（题干超长）且学科含语文/英语：那是「一篇材料 + 几道小题」的正常题，保留
备份 _pool_gate_bak，台账 data\\export\\存量flag分流出池台账_20261212.csv
用法: python _pool_gate_sweep.py [--apply] [--exclude-lang-long]
"""
import argparse, collections, csv, os, re, sqlite3, sys

DB = r'E:\jin\netclass\data\app.db'
OUT = r'E:\jin\netclass\data\export\存量flag分流出池台账_20261212.csv'

# 例外：长题干的语文/英语阅读材料保留（不是问题题）
LANG_LONG = ('stem_long',)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--apply', action='store_true')
    ap.add_argument('--exclude-lang-long', action='store_true', help='连语英长题也出池')
    a = ap.parse_args()
    c = sqlite3.connect(DB)
    c.row_factory = sqlite3.Row
    subj = {r[0]: r[1] or '' for r in c.execute("SELECT id,subject FROM resources")}

    rows = c.execute("""SELECT f.qid,f.flag,f.sev,q.resource_id,q.stem
                        FROM quality_flags f JOIN questions q ON q.id=f.qid
                        WHERE f.active=1 AND q.pickable=1 ORDER BY f.qid""").fetchall()
    keep_lang, drop, seen = [], [], set()
    for r in rows:
        sj = subj.get(r['resource_id'], '')
        if (not a.exclude_lang_long) and r['flag'] in LANG_LONG and re.search(u'语文|英语', sj):
            keep_lang.append((r['qid'], r['flag'], sj))
            continue
        if r['qid'] in seen:
            continue
        seen.add(r['qid'])
        drop.append((r['qid'], r['resource_id'], r['flag'], r['sev'], sj, r['stem'] or ''))

    print('在池命中 flag %d 条，去重题 %d；例外保留(语英长题) %d 条；计划出池 %d 题' % (
        len(rows), len(seen) + len(set(x[0] for x in keep_lang)), len(keep_lang), len(drop)))
    print('按 flag：', dict(collections.Counter(x[2] for x in drop).most_common(10)))
    print('出池后池子：', c.execute("SELECT COUNT(*) FROM questions WHERE pickable=1").fetchone()[0] - len(drop))
    for x in drop[:3]:
        print('  q%d %s %s %r' % (x[0], x[2], x[4], x[5][:60]))

    with open(OUT, 'w', newline='', encoding='utf-8-sig') as f:
        w = csv.writer(f)
        w.writerow(['题ID', '卷ID', 'flag', 'sev', '学科', '题干'])
        for x in drop:
            w.writerow([x[0], x[1], x[2], x[3], x[4], x[5][:120].replace('\n', ' ')])
    print('台账 ->', OUT)

    if not a.apply:
        print('（dry run）')
        return
    at = __import__('time').strftime('%Y-%m-%d %H:%M:%S')
    c.execute("CREATE TABLE IF NOT EXISTS _pool_gate_bak(qid INTEGER PRIMARY KEY,rid INTEGER,flag TEXT,at TEXT)")
    c.executemany("INSERT OR REPLACE INTO _pool_gate_bak VALUES(?,?,?,?)",
                  [(x[0], x[1], x[2], at) for x in drop])
    c.executemany("UPDATE questions SET pickable=0 WHERE id=?", [(x[0],) for x in drop])
    c.commit()
    print('已出池 %d 题；在池剩 %d' % (len(drop),
          c.execute("SELECT COUNT(*) FROM questions WHERE pickable=1").fetchone()[0]))


main()

# -*- coding: utf-8 -*-
"""落库前人工核对：把库内现状与沙盒结果逐条并列打印"""
import os
import sqlite3
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import config
import replay as R

rid = int(sys.argv[1])
ret, log, rows = R.replay(rid)
print('沙盒：%s  %s  题数 %d' % (ret.get('status'), ret.get('msg', '')[:60], len(rows)))
for ln in log.strip().splitlines():
    print('  |', ln)

c = sqlite3.connect(config.DB_PATH, timeout=30)
c.execute('PRAGMA busy_timeout=900000')
old = c.execute("SELECT seq,src_seq,stem,answer,analysis,qtype,pickable FROM questions "
                "WHERE resource_id=? ORDER BY seq", (rid,)).fetchall()
name = c.execute("SELECT name,path FROM resources WHERE id=?", (rid,)).fetchone()
c.close()
print('\n卷名：%s' % (name[0] if name else '?'))
print('\n==== 库内现状 %d 题 ====' % len(old))
for r in old:
    print('seq%-3s src%-4s [%s] p%d  题干=%s' % (r[0], r[1], r[5], r[6], (r[2] or '')[:56].replace('\n', ' ')))
    print('        答案=%s' % (r[3] or '')[:70].replace('\n', ' '))
print('\n==== 沙盒结果 %d 题 ====' % len(rows))
for q in rows:
    print('seq%-3s src%-4s [%s] p%d  题干=%s' % (q['seq'], q['src_seq'], q['qtype'], q['pickable'],
                                                (q['stem'] or '')[:56].replace('\n', ' ')))
    print('        答案=%s' % (q['answer'] or '')[:70].replace('\n', ' '))

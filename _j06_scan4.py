# -*- coding: utf-8 -*-
"""D443 扫描 v4：A 题干截断进选项首项（o0 带结尾提问括号）· B 根式被抽平"""
import json
import re
import sqlite3

con = sqlite3.connect(r"E:\jin\netclass\data\app.db", timeout=900)
con.row_factory = sqlite3.Row
cur = con.cursor()
cur.execute('PRAGMA busy_timeout=900000')

MARK = re.compile(u'^[ \\u3000]*[ABCD][．.、]')
ASK = re.compile(u'（[ \\u3000]*）|\\([ \\u3000]*\\)')

rows = cur.execute("select id,stem,options,answer,resource_id,pickable from questions where qtype='choice'").fetchall()
A = []
for r in rows:
    stem = r['stem'] or ''
    try:
        opts = json.loads(r['options'] or '[]')
    except Exception:
        continue
    if len(opts) < 4 or MARK.match(opts[0] or ''):
        continue
    o0 = opts[0] or ''
    if len(o0) < 15 or not ASK.search(o0):
        continue
    if not re.search(u'[\\u4e00-\\u9fff]', stem):
        continue
    A.append((r['id'], r['resource_id'], r['pickable'], stem, opts, r['answer']))
print('A 题干被切进选项首项（o0 含结尾提问括号）：', len(A), '题，在池', sum(1 for x in A if x[2] == 1))
for x in A[:6]:
    print('  #%s rid=%s pick=%s\n    stem=%r\n    o0=%r' % (x[0], x[1], x[2], x[3][-70:], x[4][0][:80]))

OPTR = re.compile(u'(?<![0-9])[0-9][ \\u3000][1-9](?![0-9])')
brows = cur.execute("select id,resource_id,pickable,stem,options from questions where qtype='choice'").fetchall()
B = [r for r in brows if OPTR.search(r['options'] or '')]
print('\nB 选项含「数字 空格 单数字」（2√5 被抽成 2 5）：', len(B), '题，在池', sum(1 for r in B if r['pickable'] == 1))
print('   涉及卷', len(set(r['resource_id'] for r in B)))
for r in B[:6]:
    print('  #%s rid=%s pick=%s %r' % (r['id'], r['resource_id'], r['pickable'], (r['options'] or '')[:90]))
con.close()

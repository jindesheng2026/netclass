# -*- coding: utf-8 -*-
"""D443 扫描 v2：A 题干被切进选项首项（括号未闭合）· B 根式/平方被抽掉"""
import json
import re
import sqlite3

con = sqlite3.connect(r"E:\jin\netclass\data\app.db", timeout=900)
con.row_factory = sqlite3.Row
cur = con.cursor()
cur.execute('PRAGMA busy_timeout=900000')

MARK = re.compile(u'^[ \\u3000]*[ABCD][．.、]')


def unbal(t):
    return (t.count(u'（') + t.count(u'(')) - (t.count(u'）') + t.count(u')'))


rows = cur.execute("select id,stem,options,answer,resource_id,pickable from questions where qtype='choice'").fetchall()
A = []
for r in rows:
    stem = r['stem'] or ''
    if '【IMG:' not in stem or unbal(stem) <= 0:
        continue
    try:
        opts = json.loads(r['options'] or '[]')
    except Exception:
        continue
    if len(opts) < 4 or MARK.match(opts[0] or ''):
        continue
    o0 = opts[0] or ''
    if not re.search(u'[\\u4e00-\\u9fff]', o0):
        continue
    A.append((r['id'], r['resource_id'], r['pickable'], stem, o0))
print('A 括号未闭合+图+首项是续句：', len(A), '题，在池', sum(1 for x in A if x[2] == 1))
for x in A[:8]:
    print('  #%s rid=%s pick=%s\n    stem=%r\n    o0=%r' % (x[0], x[1], x[2], x[3][-70:], x[4][:70]))

# B：孤立的「数字 空格 单数字」→ 根式被抽平
BR = re.compile(u'(?<![0-9A-Za-z\\u4e00-\\u9fff])[0-9][ \\u3000][1-9](?![0-9])')
brows = cur.execute("select id,resource_id,stem,options,answer,pickable from questions where qtype in ('choice','fill') and (stem like '%　%' or stem like '% %')").fetchall()
B = []
for r in brows:
    s = r['stem'] or ''
    m = BR.findall(s)
    if m:
        B.append((r['id'], r['resource_id'], r['pickable'], m[:3], s))
print('\nB 疑似根式抽平：', len(B), '题，在池', sum(1 for x in B if x[2] == 1))
for x in B[:8]:
    print('  #%s rid=%s %r %r' % (x[0], x[1], x[3], x[4][:90]))
con.close()

# -*- coding: utf-8 -*-
"""D443 扫描：题干被切成选项首项（选项首项不以选项标记开头）"""
import json
import re
import sqlite3

con = sqlite3.connect(r"E:\jin\netclass\data\app.db", timeout=900)
con.row_factory = sqlite3.Row
cur = con.cursor()
cur.execute('PRAGMA busy_timeout=900000')

MARK = re.compile(u'^[ \\u3000]*[ABCD][．.、]')
rows = cur.execute("select id,stem,options,answer,resource_id,pickable from questions where qtype='choice'").fetchall()
print('choice 题', len(rows))
bad = []
for r in rows:
    try:
        opts = json.loads(r['options'] or '[]')
    except Exception:
        continue
    if len(opts) != 4:
        continue
    first = (opts[0] or '')
    if MARK.match(first):
        continue
    if re.search(u'[\\u4e00-\\u9fff]', first) and len(first) > 12:
        bad.append((r['id'], r['resource_id'], r['stem'], opts, r['answer'], r['pickable']))
print('可疑（首项像题干续句）', len(bad), '题，在池', sum(1 for b in bad if b[5] == 1))
for b in bad[:8]:
    print('  #%s rid=%s pick=%s\n    stem=%r\n    o0=%r' % (b[0], b[1], b[5], b[2][:90], b[3][0][:80]))
con.close()

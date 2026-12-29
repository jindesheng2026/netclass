# -*- coding: utf-8 -*-
import sqlite3, re, sys, os
sys.path.insert(0, r'E:\jin\netclass')
os.chdir(r'E:\jin\netclass')
import qa

c = sqlite3.connect(r'E:\jin\netclass\data\app.db', timeout=900)
c.execute('PRAGMA busy_timeout=900000')
cur = c.cursor()
cols = [x[1] for x in cur.execute('PRAGMA table_info(questions)').fetchall()]

UNIT = r'(?:°|度|cm|mm|km|m|元|人|个|天|小时|分钟|千克|克|吨|米|倍|%|％)'
resid = []
for qid, ans, stem in cur.execute("select id,answer,stem from questions where pickable=1 and has_answer=1 and qtype='fill'"):
    num = re.match(r'^([0-9]+(?:\.[0-9]+)?)', (ans or '').strip())
    if not num:
        continue
    m = re.search(r'＝\s*' + re.escape(num.group(1)) + r'\s*' + UNIT + r'?\s*[．。\.]?\s*$', stem, re.M)
    if m:
        resid.append((qid, num.group(1), stem[max(0, m.start() - 30):m.start()].replace('\n', ' '), stem[m.start():m.end()]))
print('resid', len(resid))
for r in resid:
    print(' ', r[0], 'ans=', r[1], '|', r[2][-30:], '|', r[3])

flags = []
for qid in [x[0] for x in cur.execute('select id from _o26_bak').fetchall()]:
    row = cur.execute('select * from questions where id=?', (qid,)).fetchone()
    d = dict(zip(cols, row))
    chk = qa.check_q(d)
    if chk:
        flags.append((qid, chk))
print('qc flags', len(flags))
for f in flags[:8]:
    print(' ', f[0], str(f[1])[:150])

print('pool', cur.execute('select count(*) from questions where pickable=1').fetchone()[0],
      'all', cur.execute('select count(*) from questions').fetchone()[0])

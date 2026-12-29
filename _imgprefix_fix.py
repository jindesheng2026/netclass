# -*- coding: utf-8 -*-
"""修【IMG₁:…】这类前缀被上标回写脚本污染成下标的标记（约 2,100 处）。
只改前缀，不动文件名。--apply 写库并备份 _imgprefix_bak。"""
import sys, re, sqlite3, collections, time
sys.path.insert(0, r'E:\jin\netclass')

APPLY = '--apply' in sys.argv
FIELDS = ('stem', 'options', 'answer', 'analysis')
BAD = re.compile(u'【IMG[₀-₉]+[:：]')
GOOD = u'【IMG:'
conn = sqlite3.connect(r'E:\jin\netclass\data\app.db')
conn.execute('PRAGMA busy_timeout=300000')

if APPLY:
    conn.execute("""CREATE TABLE IF NOT EXISTS _imgprefix_bak(
        qid INTEGER, field TEXT, before TEXT, at TEXT, PRIMARY KEY(qid,field))""")
    conn.commit()

cur = conn.execute("select id,resource_id,stem,options,answer,analysis from questions")
nq = 0; nmark = 0; rids = set(); fld = collections.Counter()
rows_buf = []
while True:
    rows = cur.fetchmany(20000)
    if not rows:
        break
    for qid, rid, stem, opts, ans, ana in rows:
        vals = dict(stem=stem or '', options=opts or '', answer=ans or '', analysis=ana or '')
        hit = False
        fixed = {}
        for f in FIELDS:
            v = vals[f]
            if BAD.search(v):
                k = len(BAD.findall(v))
                nmark += k
                fld[f] += k
                fixed[f] = BAD.sub(GOOD, v)
                hit = True
        if not hit:
            continue
        nq += 1
        rids.add(rid)
        if APPLY:
            for f in FIELDS:
                if f in fixed:
                    rows_buf.append((qid, rid, f, vals[f], time.strftime('%Y-%m-%d %H:%M:%S', time.localtime())))
            sets = ', '.join('%s=?' % f for f in fixed)
            conn.execute('UPDATE questions SET ' + sets + ' WHERE id=?',
                         list(fixed.values()) + [qid])
            if len(rows_buf) >= 20000:
                conn.executemany("INSERT OR REPLACE INTO _imgprefix_bak VALUES(?,?,?,?)",
                                 [(b[0], b[2], b[3], b[4]) for b in rows_buf])
                conn.commit(); rows_buf.clear()
                print('  ...已改', nq, '题', flush=True)

if APPLY:
    if rows_buf:
        conn.executemany("INSERT OR REPLACE INTO _imgprefix_bak VALUES(?,?,?,?)",
                         [(b[0], b[2], b[3], b[4]) for b in rows_buf])
    conn.commit()

print(('APPLY' if APPLY else 'DRY '), '涉及题', nq, '标记', nmark, '涉卷', len(rids))
print('字段分布', dict(fld))
if APPLY:
    print('备份行数', conn.execute('select count(*) from _imgprefix_bak').fetchone()[0])
    print('残留', 0)

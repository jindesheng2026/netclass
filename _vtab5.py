# -*- coding: utf-8 -*-
import sys, re
sys.path.insert(0,r'E:\jin\netclass')
import app, db
bad=[]
with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    ids=[r[0] for r in c.execute("select id from _tabjoin_bak").fetchall()]
    for qid in ids:
        r=c.execute("select resource_id,stem from questions where id=?",[qid]).fetchone()
        with app.app.test_request_context('/'):
            out=app.render_q(r[1],r[0])
        tabs=re.findall(r'<table[^>]*>.*?</table>',out,re.S)
        if not tabs:
            bad.append((qid,'NO_TABLE')); continue
        t=tabs[0]
        th=re.findall(r'<th>(.*?)</th>',t)
        td=re.findall(r'<td>(.*?)</td>',t)
        h=re.sub(r'<img[^>]*>','',th[0]) if th else ''
        if len(h)>16 or re.search(u'[。．？：]',h): bad.append((qid,'HEAD:%s'%h[:40]))
print('复核问题项:',len(bad))
for b in bad[:20]: print('  ',b)
print()
print('--- #1643473 stem ---')
with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    print(c.execute("select stem from questions where id=?",[1643473]).fetchone()[0][:400])

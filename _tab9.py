# -*- coding: utf-8 -*-
import sys, re
sys.path.insert(0,r'E:\jin\netclass')
import db, app
CAND=u'。．？：:？'
def valid(l,r):
    return len(l)>=8 and bool(r) and l.count(u'【IMG')==l.count(u'】')
def split_head(head):
    for i in range(len(head)-1, 0, -1):
        if head[i] in CAND:
            l=head[:i+1].strip(); r=head[i+1:].strip()
            if valid(l,r): return l,r
    for i in range(len(head)-1, 0, -1):
        if head[i] in u'）)':
            l=head[:i+1].strip(); r=head[i+1:].strip()
            if valid(l,r): return l,r
    return None
with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    old=c.execute("select stem from _tabjoin_bak where id=?",[2169382]).fetchone()[0]
    print('原始:',repr(old[:120]))
    r=split_head(old.split('|',1)[0].strip())
    print('拆点:',(r[0][-24:] if r else None),'||',(r[1][:24] if r else None))
    if r and r[1].strip().endswith(u'进球数'):
        new=r[0]+'\n'+r[1]+' |'+old.split('|',1)[1]
        c.execute('update questions set stem=? where id=?',[new,2169382])
        c.commit(); print('已修')
    ids=[x[0] for x in c.execute("select id from _tabjoin_bak").fetchall()]
    bad=[]
    for q in ids:
        rr=c.execute("select resource_id,stem from questions where id=?",[q]).fetchone()
        with app.app.test_request_context('/'):
            out=app.render_q(rr[1],rr[0])
        tabs=re.findall(r'<table[^>]*>.*?</table>',out,re.S)
        if not tabs: bad.append((q,'NO_TABLE')); continue
        th=re.findall(r'<th>(.*?)</th>',tabs[0])
        h=re.sub(r'<img[^>]*>','',th[0]) if th else ''
        if len(h)>16 or re.search(u'[。．？：]',h): bad.append((q,'HEAD:'+h[:40]))
    print('终核问题:',len(bad),'/',len(ids))
    for b in bad: print('  ',b)

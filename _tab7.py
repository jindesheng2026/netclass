# -*- coding: utf-8 -*-
import sys, re
sys.path.insert(0,r'E:\jin\netclass')
import db, app
CAND=u'。．？：:？'
def split_head(head):
    for i in range(len(head)-1, 0, -1):
        if head[i] in CAND:
            left=head[:i+1].strip(); right=head[i+1:].strip()
            if len(left)>=8 and right and not left.endswith(u'】'): return left,right
    for i in range(len(head)-1, 0, -1):
        if head[i] in u'）)':
            left=head[:i+1].strip(); right=head[i+1:].strip()
            if len(left)>=8 and right and not left.endswith(u'】'): return left,right
    return None
def apply_head(st):
    lines=st.split('\n')
    for i,ln in enumerate(lines):
        if ln.count('|')>=2:
            r=split_head(ln.split('|',1)[0].strip())
            if r:
                lines[i]=r[1]+' |'+ln.split('|',1)[1]
                lines.insert(i,r[0])
            break
    return '\n'.join(lines)
with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    c.execute('create table if not exists _tab7_bak as select * from questions where 0')
    c.execute('delete from _tab7_bak')
    ok=[]
    for qid in (2169382,1678120,1680224,1778636,1778955,1786024):
        st=c.execute("select stem from questions where id=?",[qid]).fetchone()[0]
        new=apply_head(st)
        if new==st: print('未变',qid); continue
        c.execute('insert into _tab7_bak select * from questions where id=?',[qid])
        c.execute('update questions set stem=? where id=?',[new,qid]); ok.append(qid)
    qid=2112127
    st=c.execute("select stem from questions where id=?",[qid]).fetchone()[0]
    new=re.sub(u'(?<=[a-z0-9])\\s*\\|\\s*(百分比)\\s*\\|', u'\\n\\1 |', st)
    if new!=st:
        c.execute('insert into _tab7_bak select * from questions where id=?',[qid])
        c.execute('update questions set stem=? where id=?',[new,qid]); ok.append(qid)
    c.commit()
    print('改动',ok)
    # 最终复核
    ids=[r[0] for r in c.execute("select id from _tabjoin_bak").fetchall()]
    bad=[]
    for q in ids:
        r=c.execute("select resource_id,stem from questions where id=?",[q]).fetchone()
        with app.app.test_request_context('/'):
            out=app.render_q(r[1],r[0])
        tabs=re.findall(r'<table[^>]*>.*?</table>',out,re.S)
        if not tabs: bad.append((q,'NO_TABLE')); continue
        th=re.findall(r'<th>(.*?)</th>',tabs[0])
        h=re.sub(r'<img[^>]*>','',th[0]) if th else ''
        if len(h)>16 or re.search(u'[。．？：]',h): bad.append((q,'HEAD:'+h[:36]))
    print('最终复核问题:',len(bad),'/',len(ids))
    for b in bad: print('  ',b)

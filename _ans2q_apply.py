# -*- coding: utf-8 -*-
import sys, re, csv
sys.path.insert(0,r'E:\jin\netclass')
import db
SRC=re.compile(r'[（(]\s*20\d\d\s*[·・\.]')
TRIMLINE=re.compile(r'^(【题组[^】]*】|【变式[^】]*】|【例[^】]*】|\d+[．.、]|【IMG:[^】]*】)\s*$')
METHKW=re.compile(r'^(设出|方程思想|难点是|注意|方法|思想|思路|技巧|小结|知识点|要点|总结|解法|步骤|分析)')
def clean(u): return ''.join(ch for ch in u if not (0xD800<=ord(ch)<=0xDFFF))
with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    for t in ('_meth_out_bak','_anltrunc_bak'):
        if not c.execute("select count(*) from sqlite_master where type='table' and name=?",[t]).fetchone()[0]:
            c.execute('create table %s as select * from questions where 0'%t)
    # --- A 族：方法段占 stem 出池 ---
    arows=[]
    for vid in (733773,733812):
        for r in c.execute("select id,seq,stem from questions where resource_id=? and pickable=1 order by seq",[vid]).fetchall():
            s=(r[2] or '').strip()
            first=s.split('\n')[0].strip() if s else ''
            if len(s)<250 and len(first)<=16 and METHKW.match(first):
                arows.append((r[0],vid,r[1],first))
    r=c.execute("select id,seq,stem from questions where resource_id=734803 and seq=39 and pickable=1").fetchone()
    if r: arows.append((r[0],734803,39,'分析问题'))
    for qid,vid,seq,first in arows:
        c.execute('insert into _meth_out_bak select * from questions where id=?',[qid])
        c.execute('update questions set pickable=0 where id=?',[qid])
    # --- B 族：analysis 截断 ---
    rows=c.execute("select id,resource_id,seq,analysis from questions where pickable=1 and length(analysis)>0").fetchall()
    brows=[]
    for qid,rid,seq,al in rows:
        m=SRC.search(al or '')
        if not m or m.start()<40: continue
        head=(al or '')[:m.start()].rstrip()
        lines=head.split('\n')
        while lines and (not lines[-1].strip() or TRIMLINE.match(lines[-1].strip())):
            lines.pop()
        new='\n'.join(lines).rstrip()
        if not new or len(new)<40: continue
        nxt=c.execute("select id from questions where resource_id=? and seq=?",[rid,seq+1]).fetchone()
        c.execute('insert into _anltrunc_bak select * from questions where id=?',[qid])
        c.execute('update questions set analysis=? where id=?',[new,qid])
        brows.append([qid,rid,seq,clean(al or '')[:80],clean(new[-60:])])
    c.commit()
    print('A 族出池',len(arows))
    for x in arows: print('  q',x[0],'rid',x[1],'s',x[2],'|',x[3])
    print('B 族截断解析',len(brows))
    p1=r'E:\jin\netclass\data\export\讲义方法段_出池_20261214.csv'
    with open(p1,'w',encoding='utf-8-sig',newline='') as f:
        w=csv.writer(f); w.writerow(['qid','rid','seq','方法段首行']); w.writerows(arows)
    p2=r'E:\jin\netclass\data\export\解析吞下一题_截断_20261214.csv'
    with open(p2,'w',encoding='utf-8-sig',newline='') as f:
        w=csv.writer(f); w.writerow(['qid','rid','seq','原文尾(被截掉部分前80字)','截断后结尾60字']); w.writerows(brows)
    print('台账',p1,'|',p2,'行',len(brows))
    print('池',c.execute('select count(*) from questions where pickable=1').fetchone()[0])
    print('1895523 anl 后:',(c.execute('select analysis from questions where id=1895523').fetchone()[0] or '')[-80:].replace('\n','⏎'))

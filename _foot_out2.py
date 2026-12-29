# -*- coding: utf-8 -*-
import sys, re, csv
sys.path.insert(0,r'E:\jin\netclass')
import db
FOOT=re.compile(r'(?:（学生版）|（解析版）|(?:学生版|解析版)$|分层练习|同步练习|综合测试|考点训练|资料库|第\s*[0-9一二三四五六七八九十]+\s*讲)')
def cl(s,n):
    s=(s or '').replace('\n','⏎')
    return ''.join(ch for ch in s if not (0xD800<=ord(ch)<=0xDFFF))[:n]
with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    rows=c.execute("select q.id,q.resource_id,q.seq,q.stem,r.name from questions q join resources r on r.id=q.resource_id where q.pickable=1").fetchall()
    hit=[]
    for qid,rid,seq,st,nm in rows:
        st=st or ''
        for ln in st.split('\n'):
            if len(ln)<70 and FOOT.search(ln) and not re.match(r'^\s*(?:【IMG|[（(][0-9A-D一-四])',ln):
                hit.append((qid,rid,seq,st,ln,nm)); break
    print('出池候选',len(hit))
    c.execute('drop table if exists _foot_out_bak')
    c.execute('create table _foot_out_bak as select * from questions where id in (%s)'%','.join(str(x[0]) for x in hit))
    c.executemany("update questions set pickable=0, txt_bad=?, txt_reason=? where id=?",
                  [('题干内嵌页脚卷名','页脚/页眉卷名行夹在题干中，未剥且按要求不修规则', x[0]) for x in hit])
    c.commit()
    print('备份 _foot_out_bak',c.execute('select count(*) from _foot_out_bak').fetchone()[0])
    print('池内',c.execute('select sum(pickable) from questions').fetchone()[0])
    p=r'E:\jin\netclass\data\export\页脚卷名残留_出池清单_20261213.csv'
    with open(p,'w',encoding='utf-8-sig',newline='') as f:
        w=csv.writer(f); w.writerow(['qid','rid','seq','残留行','题干','卷名'])
        for qid,rid,seq,st,ln,nm in hit:
            w.writerow([qid,rid,seq,cl(ln,60),cl(st,140),cl(nm,70)])
    print('清单',p)

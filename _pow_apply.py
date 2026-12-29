# -*- coding: utf-8 -*-
import sys, re, csv, datetime
sys.path.insert(0,r'E:\jin\netclass')
import db
csv.field_size_limit(1<<30)
def clean(s): return re.sub(u'[\ud800-\udfff]','',s or '')
rows=[]
with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    c.execute("create table if not exists _pow_bak as select * from questions where 0")
    before=c.execute("select count(*) from questions where pickable=1").fetchone()[0]
    # --- q1241647 ---
    st,op,al=c.execute("select stem,options,analysis from questions where id=1241647").fetchone()
    c.execute("insert into _pow_bak select * from questions where id=1241647")
    newop='["a⁵+a²=a⁷", "(a³)²=a⁵", "a³⋅a⁵=a⁸", "a⁶÷a²=a³"]'
    nal=al
    for a,b in [('a5 + a² = a5 + a²','a⁵ + a² = a⁵ + a²'),('()²\nB、 a³ = a6','B、(a³)² = a⁶'),
                ('a³ ⋅a5 = a8 ','a³⋅a⁵ = a⁸'),('a6 ÷a² = a4','a⁶ ÷a² = a⁴')]:
        nal=nal.replace(a,b)
    c.execute("update questions set options=?,analysis=? where id=?",[newop,nal,1241647])
    rows.append([1241647,14666,6,'choice','选项 4 处 + 解析 4 处：a5→a⁵、a2→a²、(a3)2→(a³)²、a6→a⁶、a8→a⁸','修复'])
    # --- q1241652 ---
    s2=c.execute("select stem from questions where id=1241652").fetchone()[0]
    c.execute("insert into _pow_bak select * from questions where id=1241652")
    c.execute("update questions set stem=? where id=?",[s2.replace('2ab2=','2ab²='),1241652])
    rows.append([1241652,14666,11,'fill','题干 2ab2 → 2ab²','修复'])
    # --- q1241663 ---
    s3=c.execute("select stem from questions where id=1241663").fetchone()[0]
    c.execute("insert into _pow_bak select * from questions where id=1241663")
    c.execute("update questions set stem=? where id=?",[s3.replace('y=ax2+bx+c','y=ax²+bx+c'),1241663])
    rows.append([1241663,14666,22,'solve','题干 y=ax2+bx+c → y=ax²+bx+c','修复'])
    # --- q1241653 出池 ---
    s4=c.execute("select stem from questions where id=1241653").fetchone()[0]
    c.execute("insert into _pow_bak select * from questions where id=1241653")
    c.execute("update questions set pickable=0 where id=?",[1241653])
    c.execute("insert into quality_flags(qid,rid,flag,sev,detail,detected_at,source,active) values(?,?,?,?,?,?,?,1)",
              [1241653,14666,'pow_mixed',1,'下标/上标全乱：x1、x² 混写，题干出现 x x1 2 碎片',datetime.datetime.now().isoformat(' '),'pow_fix'])
    rows.append([1241653,14666,12,'fill','下标上标混写、题干碎片化，不可修','出池'])
    after=c.execute("select count(*) from questions where pickable=1").fetchone()[0]
    print('池量 %d -> %d'%(before,after))
    print('备份 _pow_bak',c.execute("select count(*) from _pow_bak").fetchone()[0])
p=r'E:\jin\netclass\data\export\指数上标_修复_20261214.csv'
with open(p,'w',newline='',encoding='utf-8-sig') as f:
    w=csv.writer(f); w.writerow(['qid','rid','seq','qtype','改动','处置']); w.writerows(rows)
print('台账',p,len(rows))

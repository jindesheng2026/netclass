# -*- coding: utf-8 -*-
import sys, re, random
sys.path.insert(0,r'E:\jin\netclass')
import db
NQ=re.compile(r'\n[ \t]*[0-9]{1,2}[．.、][^\n]{10,90}')
ASK=re.compile(r'（）|\(\)|___|？|求|计算|下列|若')
with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    # 1 条出池
    if not c.execute("select count(*) from sqlite_master where name='_mix2_bak'").fetchone()[0]:
        c.execute("create table _mix2_bak as select * from questions where id=1915624"); c.commit()
    c.execute("update questions set pickable=0,txt_bad=?,txt_reason=? where id=1915624",
              ['题干吞并下一题(分式拆行)','分式分子分母分离，尾部并入下一道选择题'])
    c.commit(); print('1915624 已出池')
    # 全库同类扫描
    rows=c.execute("select id,resource_id,seq,stem from questions where pickable=1").fetchall()
hit=[]
for qid,rid,seq,st in rows:
    st=st or ''
    for m in NQ.finditer(st):
        ln=m.group(0).strip()
        n=int(re.match(r'[0-9]{1,2}',ln).group(0))
        if n<=3 and n!=seq and ASK.search(ln):
            hit.append((qid,rid,seq,ln[:90])); break
print('池内疑似吞并下一题(数字题号行+提问词):',len(hit))
for r in random.sample(hit,10) if len(hit)>=10 else hit:
    print('qid=%s rid=%s seq=%s | 行:%s'%(r[0],r[1],r[2],r[3].replace('\n',' ')[:80]))

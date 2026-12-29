# -*- coding: utf-8 -*-
import sys, re
sys.path.insert(0,r'E:\jin\netclass')
import db
LOW=re.compile(r'(?<=[a-z])2(?![0-9])')
with db.db() as c:
    c.execute('PRAGMA busy_timeout=600000')
    c.execute('drop table if exists _exp2_bak')
    c.execute('create table _exp2_bak as select * from questions where id=1887987')
    r=c.execute('select stem,answer,analysis from questions where id=1887987').fetchone()
    def fix(s): return (s or '').replace('ax2','ax²')
    c.execute('update questions set stem=?,answer=?,analysis=? where id=1887987',[fix(r[0]),fix(r[1]),fix(r[2])])
    c.commit()
    print('1847987 题干:',c.execute('select substr(stem,1,90) from questions where id=1887987').fetchone()[0])
    print('--- 该卷 34 题中其他含 [a-z]2 的 ---')
    rows=c.execute('select id,seq,stem,pickable from questions where resource_id=734335 order by seq').fetchall()
n=0
for qid,seq,st,pk in rows:
    s=st or ''
    if LOW.search(s):
        n+=1; print('qid=%s seq=%s pk=%s | %s'%(qid,seq,pk,s[:80].replace('\n',' ')))
print('该卷含疑似上标丢失',n,'/',len(rows))

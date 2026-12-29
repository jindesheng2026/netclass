# -*- coding: utf-8 -*-
import sys, re
sys.path.insert(0,r'E:\jin\netclass')
import db
LOW=re.compile(r'[a-z]\d(?![0-9])')
UP=re.compile(r'[A-Z]\d')
with db.db() as c:
    c.execute('PRAGMA busy_timeout=300000')
    rows=c.execute('select id,seq,stem,pickable,has_answer from questions where resource_id=735578 order by seq').fetchall()
print('卷内',len(rows),'池内',sum(r[3] for r in rows))
bad=[r for r in rows if len(LOW.findall(r[2] or '')+LOW.findall(r[2] or ''))>=1 and not UP.search(r[2] or '') and len(LOW.findall(r[2] or ''))>=2]
print('仍含小写数字幂样:',len(bad))
for r in bad:
    print('seq=%s pk=%s | %s'%(r[1],r[3],repr((r[2] or '')[:95])))
print('--- 用户题 1746794 现文本 ---')
print(c.execute('select stem,answer,pickable from questions where id=1746794').fetchone()[0])

# -*- coding: utf-8 -*-
import sys, re
sys.path.insert(0,r'E:\jin\netclass')
import db
PUN=u' ．。，；：、'
def norm(s): return re.sub(r'\s+','',s or '')
hits=[]
with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    rows=c.execute("""select id,stem,answer,qtype from questions
                      where pickable=1 and has_answer=1 and stem is not null and answer is not null""").fetchall()
print('池内有答案题:',len(rows))
for qid,st,an,qt in rows:
    a=norm(an).strip(PUN)
    if not a or len(a)>6: continue
    if a in (u'略',u'见解析',u'无解'): continue
    s=norm(st).rstrip(PUN)
    if s.endswith(a) and len(s)>len(a)+8:
        # 排除题干本身以数字结尾的合法题（如“共38人”）、以及答案就是题干末词
        hits.append((qid,a,s[-40:]))
print('题干尾部黏答案值:',len(hits))
for h in hits[:25]: print(' ',h[0],'| ans=',h[1],'| tail=',h[2])

# -*- coding: utf-8 -*-
import sys, re, random
sys.path.insert(0,r'E:\jin\netclass')
import db
NQ=re.compile(r'\n[ \t]*[0-9]{1,2}[．.、]')
OPT=re.compile(r'[A-D][．.、]')
with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    rows=c.execute("select id,resource_id,seq,stem from questions where pickable=1").fetchall()
hit=[]
for qid,rid,seq,st in rows:
    st=st or ''
    if len(st)<60: continue
    tail=st[-180:]
    m=list(NQ.finditer(tail))
    if not m: continue
    # 最后一个数字题号行之后是否出现选项字母
    last=m[-1]
    after=tail[last.end():]
    if len(OPT.findall(after))>=2:
        hit.append((qid,rid,seq,st)); continue
print('池内疑似尾部并入下一选择题:',len(hit))
def cl(s,n):
    s=(s or '').replace('\n','⏎')
    return ''.join(ch for ch in s if not (0xD800<=ord(ch)<=0xDFFF))[:n]
random.seed(61)
for r in random.sample(hit,10) if len(hit)>=10 else hit:
    print('---- qid=%s rid=%s seq=%s'%(r[0],r[1],r[2]))
    print('  尾:',cl(r[3][-150:],150))

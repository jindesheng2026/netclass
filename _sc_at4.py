# -*- coding: utf-8 -*-
import sys, re
sys.path.insert(0,r'E:\jin\netclass')
import db
PUN=u' ．。，；：、,;:.'
def norm(s): return re.sub(r'\s+','',s or '')
U=[]  # 下划线后接答案
WD=[] # 为/是/=/:/得 + 空格 + 答案
with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    rows=c.execute("""select id,stem,answer from questions where pickable=1 and has_answer=1
                      and stem like '%_%' and answer is not null""").fetchall()
    rows2=c.execute("""select id,stem,answer from questions where pickable=1 and has_answer=1
                      and stem is not null and answer is not null""").fetchall()
for qid,st,an in rows2:
    a=(an or '').strip().strip(PUN)
    if not a or len(a)>10: continue
    if not re.search(u'[0-9A-Za-z\\u4e00-\\u9fa5]', a): continue
    if re.search(u'[、，,]', a): continue
    a2=norm(a); pos=None
    for mm in re.finditer(re.escape(a2), st):
        if re.sub(r'[\s。．.,，；;]','',st[mm.end():])=='': pos=mm.start(); break
    if pos is None or pos==0: continue
    prev=st[pos-1]; prev2=st[pos-2] if pos>1 else ''
    if prev==u'_': U.append((qid,a2,st[max(0,pos-34):pos+len(a2)]))
    elif prev.isspace() and prev2 in u'为是＝=：:得': WD.append((qid,a2,st[max(0,pos-34):pos+len(a2)]))
print('下划线后直接接答案:',len(U))
for x in U[:16]: print('  ',x[0],'|',x[1],'|',x[2].replace('\n','⏎'))
print()
print('「为/是/=/:/得」+空格+答案:',len(WD))
for x in WD[:16]: print('  ',x[0],'|',x[1],'|',x[2].replace('\n','⏎'))

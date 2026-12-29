# -*- coding: utf-8 -*-
import sys, re, csv
sys.path.insert(0,r'E:\jin\netclass')
import db
PUN=u' ．。，；：、,;:.'
def norm(s): return re.sub(r'\s+','',s or '')
A=[];B=[]
with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    rows=c.execute("""select id,stem,answer from questions
                      where pickable=1 and has_answer=1 and stem is not null and answer is not null""").fetchall()
    for qid,st,an in rows:
        a=(an or '').strip().strip(PUN)
        if not a or len(a)>10: continue
        if not re.search(u'[0-9A-Za-z\\u4e00-\\u9fa5]', a): continue
        if re.search(u'[、，,]', a): continue
        a2=norm(a)
        pos=None
        for mm in re.finditer(re.escape(a2), st):
            after=st[mm.end():]
            if re.sub(r'[\s。．.,，；;]','',after)=='': pos=mm.start(); break
        if pos is None: continue
        before=st[:pos]
        if not before: continue
        prev=before[-1]
        prev2=before[-2] if len(before)>1 else ''
        if prev==u'_' or (prev.isspace() and prev2 in u'为是＝=：:得'):
            A.append((qid,a2,st[max(0,pos-30):pos+len(a2)]))
        elif prev.isspace():
            B.append((qid,a2,st[max(0,pos-30):pos+len(a2)]))
print('档A（下划线或 为/是/=/:/得 + 空格后接答案）:',len(A))
for x in A[:20]: print('  ',x[0],'|',x[1],'|',x[2].replace('\n','⏎'))
print()
print('档B（其他空白后接答案）:',len(B))
for x in B[:12]: print('  ',x[0],'|',x[1],'|',x[2].replace('\n','⏎'))

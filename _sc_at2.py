# -*- coding: utf-8 -*-
import sys, re
sys.path.insert(0,r'E:\jin\netclass')
import db
PUN=u' ．。，；：、,;:._'
def norm(s): return re.sub(r'\s+','',s or '')
hits=[]
with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    rows=c.execute("""select id,stem,answer from questions
                      where pickable=1 and has_answer=1 and stem is not null and answer is not null""").fetchall()
for qid,st,an in rows:
    a=(an or '').strip().strip(PUN)
    if not a or len(a)<1 or len(a)>10: continue
    if not re.search(u'[0-9A-Za-z\\u4e00-\\u9fa5]', a): continue
    a2=norm(a)
    if not a2: continue
    # 原文尾部：答案值后面允许跟标点/空白
    m=re.search(re.escape(a2)+u'[\\s。．.,，；;]*$', norm(st))
    if not m: continue
    s=norm(st)
    pre=s[:len(s)-len(s[len(s)-len(s):])]
    head_part=s[:m.start()]
    if not head_part: continue
    # 答案前必须是空白或下划线（说明是填空位后的空，被答案填上了）
    raw_prefix_ok=False
    # 在原文里定位：取答案值在原文中的位置
    for mm in re.finditer(re.escape(a2), st):
        after=st[mm.end():]
        if re.sub(r'[\s。．.,，；;]','',after)=='':
            before=st[:mm.start()]
            if before and (before[-1].isspace() or before[-1]==u'_'):
                raw_prefix_ok=True
            break
    if raw_prefix_ok:
        hits.append((qid,a2,st[-60:].replace('\n','⏎')))
print('高精度候选:',len(hits))
for h in hits[:40]: print(' ',h[0],'|',h[1],'|',h[2])

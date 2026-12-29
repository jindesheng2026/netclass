# -*- coding: utf-8 -*-
import os,sys,sqlite3,re
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
db=sqlite3.connect(r'file:%s?mode=ro'%config.DB_PATH,uri=True); db.row_factory=sqlite3.Row
TAGS=['【答案】','【分析】','【解析】','【详解】','【点睛】','【考点】','【专题】']
rows=db.execute("SELECT * FROM questions WHERE pickable=1").fetchall()
plan=[]
for r in rows:
    st=r['stem'] or ''
    if not st: continue
    pos=[(st.find(t),t) for t in TAGS if st.find(t)>=0]
    if not pos: continue
    i,tag=min(pos)
    if not (0.34<=i/len(st)<=0.55 and (r['analysis'] or '').strip()): continue
    front=st[:i].rstrip(); tail=st[i:]
    ans_m=re.match(r'【答案】[^\n【]*\n?',tail)
    seg=tail[ans_m.end():] if ans_m else tail
    if not seg.strip(): continue
    if len(front)<6 or len(re.findall(r'[一-鿿]',front))<4: continue
    plan.append(r)
for r in plan:
    stem_head=re.sub(r'\s+',' ',r['stem'][:55])
    ana_head=re.sub(r'\s+',' ',(r['analysis'] or '')[:55])
    print('#%d rid%s [%s]'%(r['id'],r['resource_id'],r['qtype']))
    print('  题干:',stem_head)
    print('  解析:',ana_head)
db.close()

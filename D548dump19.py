# -*- coding: utf-8 -*-
import os,sys,sqlite3,re
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
db=sqlite3.connect(r'file:%s?mode=ro'%config.DB_PATH,uri=True); db.row_factory=sqlite3.Row
rows=db.execute("""SELECT id,resource_id,qtype,stem,analysis,answer FROM questions WHERE pickable=1""").fetchall()
mid=[]
for r in rows:
    st=r['stem'] or ''
    if not st: continue
    for tag in ['【分析】','【解析】','【详解】']:
        i=st.find(tag)
        if 0<i<len(st):
            pos=i/len(st)
            if 0.34<=pos<=0.55 and (r['analysis'] or '').strip():
                mid.append((r,tag,i)); break
for r,tag,i in mid:
    st=r['stem']
    seg=st[i:]
    dup = (r['analysis'] or '').strip()[:20] in seg
    print('='*70,'#%d rid%s [%s] 标签%s@%d 题长%d 分析前20=ANAs前20?%s'%(r['id'],r['resource_id'],r['qtype'],tag,i,len(st),dup))
    print(' STEM尾段:',repr(seg[:160]))
db.close()

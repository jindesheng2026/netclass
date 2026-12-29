# -*- coding: utf-8 -*-
import os,sys,sqlite3,re
from collections import Counter
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
db=sqlite3.connect(r'file:%s?mode=ro'%config.DB_PATH,uri=True); db.row_factory=sqlite3.Row
rows=db.execute("""SELECT id,resource_id,qtype,stem,analysis FROM questions WHERE pickable=1""").fetchall()
# 中段【分析】/【解析】标签: 标签位置在题干 0.34-0.55, analysis 已有
mid=[]
for r in rows:
    st=r['stem'] or ''
    if not st: continue
    for tag in ['【分析】','【解析】','【详解】']:
        i=st.find(tag)
        if 0<i<len(st):
            pos=i/len(st)
            if 0.34<=pos<=0.55 and (r['analysis'] or '').strip():
                mid.append((r,tag,pos)); break
print('中段标签续条:',len(mid))
print('题型:',Counter(r['qtype'] for r,_,_ in mid))
for r,tag,pos in mid[:12]:
    print('  #%d rid%s [%s] %s@%.2f 题长%d'%(r['id'],r['resource_id'],r['qtype'],tag,pos,len(r['stem'] or '')))
db.close()

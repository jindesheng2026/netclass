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
        if 0<i<len(st) and 0.34<=i/len(st)<=0.55 and (r['analysis'] or '').strip():
            mid.append((r,tag,i)); break
for r,tag,i in mid:
    front=r['stem'][:i].strip()
    # 标签前是否悬空: 末尾是冒号/逗号/分号/括号未闭合
    tail=front[-1:]
    dang = tail in '：:，,、；;（(【'
    print('#%d rid%s [%s] 悬空=%s 题面尾=%r'%(r['id'],r['resource_id'],r['qtype'],dang,tail))
    print('   题面前120:',repr(front[:120]))
db.close()

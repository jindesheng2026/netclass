# -*- coding: utf-8 -*-
import os,sys,sqlite3,re
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
db=sqlite3.connect(r'file:%s?mode=ro'%config.DB_PATH,uri=True); db.row_factory=sqlite3.Row
rows=db.execute("SELECT id,resource_id rid,qtype,stem,analysis FROM questions WHERE pickable=1").fetchall()
org=['学而思','培优','新东方','猿辅导','作业帮','高途','掌门','网课','辅导','培训机构','公众号']
hit=[]
for r in rows:
    stem=r['stem'] or ''
    lines=[l.strip() for l in stem.split('\n') if l.strip()]
    # 重复行 >=3 次 的机构名
    for o in org:
        c=sum(1 for l in lines if o in l)
        if c>=2:
            hit.append((r['id'],r['rid'],o,c,len(lines))); break
print('机构重复行命中',len(hit))
for h in hit[:20]: print(h)
db.close()

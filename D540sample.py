# -*- coding: utf-8 -*-
import os,sys,sqlite3,json,re
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
db=sqlite3.connect(r'file:%s?mode=ro'%config.DB_PATH,uri=True); db.row_factory=sqlite3.Row
tags=['【解题过程】','【分析】','【详解】','【思路分析】','【名师详解】']
for t in tags:
    rows=db.execute("SELECT id,resource_id rid,qtype,has_answer,stem,analysis FROM questions WHERE pickable=1 AND stem LIKE ? ORDER BY id LIMIT 4",('%'+t+'%',)).fetchall()
    print('==========',t,'样本',len(rows))
    for r in rows:
        stem=r['stem'] or ''
        i=stem.find(t)
        print(f"#{r['id']} rid{r['rid']} [{r['qtype']}] ha={r['has_answer']} 标签@{i}/{len(stem)}")
        print('  STEM:',stem[:160].replace('\n','\\n'))
        print('  ANA:',(r['analysis'] or '')[:60].replace('\n','\\n'))
db.close()

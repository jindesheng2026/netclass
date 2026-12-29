# -*- coding: utf-8 -*-
import os,sqlite3,re,sys
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
c=sqlite3.connect(config.DB_PATH); c.row_factory=sqlite3.Row
rows=c.execute("SELECT id,stem,images,answer FROM questions WHERE resource_id=27548").fetchall()
print('rid27548 题数',len(rows))
for r in rows:
    imgs=re.findall(r'p27548_([^\]"]+)',r['images'] or '')
    ad=[x for x in imgs if x.startswith('p10_') or x.startswith('p11_')]
    if ad:
        print('-'*60)
        print(r['id'],'广告候选图',ad)
        print('  stem:',(r['stem'] or '')[:60].replace('\n',' '))
        print('  imgs:',imgs)
c.close()

# -*- coding: utf-8 -*-
import os,sqlite3,re,sys
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
c=sqlite3.connect(config.DB_PATH); c.row_factory=sqlite3.Row
# stem 含思路分析/名师详解引导词
rows=c.execute("""SELECT id,resource_id,analysis,stem,answer FROM questions
 WHERE (stem LIKE '%思路分析%' OR stem LIKE '%名师详解%' OR stem LIKE '%【详解】%' OR stem LIKE '%【分析】%')
 ORDER BY id""").fetchall()
print('stem含详解引导词 总数:',len(rows))
hit=[]
for r in rows:
    stem=r['stem'] or ''
    ana=r['analysis'] or ''
    # 引导词在 stem 即混入
    if re.search(r'思路分析[:：]|名师详解[:：]|【详解】|【分析】',stem):
        hit.append(r)
print('命中(引导词在stem):',len(hit))
for r in hit[:50]:
    print('-'*60)
    print(r['id'],'rid',r['resource_id'],'ana_len',len(ana),'| stem:',(r['stem'] or '')[:70].replace('\n',' '))
c.close()

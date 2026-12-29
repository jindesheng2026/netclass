# -*- coding: utf-8 -*-
import os,sqlite3,re,sys
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
c=sqlite3.connect(config.DB_PATH); c.row_factory=sqlite3.Row
rows=c.execute("""SELECT id,resource_id,analysis,stem,answer,has_answer FROM questions
 WHERE (stem LIKE '%思路分析%' OR stem LIKE '%名师详解%' OR stem LIKE '%【详解】%' OR stem LIKE '%【分析】%')""").fetchall()
CUE=re.compile(r'思路分析[:：]|名师详解[:：]|【详解】|【分析】')
PUNT=re.compile(r'易错提示|考点定位|点拨|点睛|好方法|设计意图|解题技巧|我的好方法')
NUM=re.compile(r'\d+(?:\.\d+)?(?:/ \d+)?')
buck={'ana_empty':0,'ana_nonempty':0,'ans_punt':0,'ans_value':0,'ans_empty':0,'stem_has_num_in_detail':0}
rids={}
for r in rows:
    stem=r['stem'] or ''
    if not CUE.search(stem): continue
    ana=r['analysis'] or ''; ans=r['answer'] or ''
    if len(ana.strip())<=2: buck['ana_empty']+=1
    else: buck['ana_nonempty']+=1
    if PUNT.search(ans): buck['ans_punt']+=1
    elif ans.strip()=='': buck['ans_empty']+=1
    else: buck['ans_value']+=1
    mt=CUE.search(stem); detail=stem[mt.start():]
    if NUM.search(detail): buck['stem_has_num_in_detail']+=1
    rids.setdefault(r['resource_id'],0); rids[r['resource_id']]+=1
print('总命中',len(rows))
for k,v in buck.items(): print(' ',k,v)
print('涉及卷数',len(rids),'卷Top5:',sorted(rids.items(),key=lambda x:-x[1])[:5])
c.close()

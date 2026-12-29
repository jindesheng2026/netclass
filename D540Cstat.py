# -*- coding: utf-8 -*-
import os,sys,sqlite3,re
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
TAIL=['【答案】','【分析】','【详解】','【思路点拨】','【思路分析】','【名师详解】','【解题过程】','【解答】','【解析】','【点睛】']
KEEP=['【考点】','【专题】','【知识点】','【科普材料】','【大国重器深圳上新】']
db=sqlite3.connect(r'file:%s?mode=ro'%config.DB_PATH,uri=True); db.row_factory=sqlite3.Row
rows=db.execute("SELECT id,resource_id rid,qtype,has_answer,stem,analysis,answer FROM questions WHERE pickable=1").fetchall()
c=[]
for r in rows:
    stem=r['stem'] or ''; ana=(r['analysis'] or '').strip()
    if not ana: continue
    if any(t in stem for t in TAIL+KEEP): c.append(r)
print('C档总',len(c))
tail=[]; keep=[]
for r in c:
    stem=r['stem'] or ''
    first_tail=sorted([(stem.find(t),t) for t in TAIL if stem.find(t)>=0])
    first_keep=sorted([(stem.find(t),t) for t in KEEP if stem.find(t)>=0])
    # 尾部混入：首个TAIL标签位置 >= 题干长*0.5 且其后无正文迹象
    if first_tail:
        i,tag=first_tail[0]
        tail.append((r['id'],r['rid'],tag,i,len(stem),bool((r['answer'] or '').strip()),r['qtype']))
    else:
        keep.append((r['id'],r['rid'],first_keep[0][1] if first_keep else '?',len(stem)))
print('含TAIL标签',len(tail),' 仅KEEP标签',len(keep))
print('--- TAIL 位置占比/answer ---')
for t in tail:
    ratio=round(t[3]/t[4],2)
    print(f"#{t[0]} rid{t[1]} {t[2]} @{t[3]}/{t[4]} ({ratio}) ans={t[5]} [{t[6]}]")
db.close()

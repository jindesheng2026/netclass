# -*- coding: utf-8 -*-
import os,sys,sqlite3,re
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
TAIL=['【答案】','【分析】','【详解】','【思路点拨】','【思路分析】','【名师详解】','【解题过程】','【解答】','【解析】','【点睛】']
db=sqlite3.connect(r'file:%s?mode=ro'%config.DB_PATH,uri=True); db.row_factory=sqlite3.Row
rows=db.execute("SELECT id,resource_id rid,qtype,has_answer,stem,analysis,answer FROM questions WHERE pickable=1").fetchall()
safe=[]; warn=[]
for r in rows:
    stem=r['stem'] or ''; ana=(r['analysis'] or '').strip()
    if not ana: continue
    pos=sorted([(stem.find(t),t) for t in TAIL if stem.find(t)>=0])
    if not pos: continue
    i,tag=pos[0]; tail=stem[i:]
    # 标签后是否还有小问编号/正文续
    after=stem[i+len(tag):]
    has_sub=bool(re.search(r'[（(]\s*[2-9]|[（(]1[）)]',after))
    ratio=i/len(stem)
    rec=(r['id'],r['rid'],tag,i,len(stem),round(ratio,2),len(after),has_sub,bool((r['answer'] or '').strip()),r['qtype'])
    if tag=='【答案】' and ratio>=0.75 and len(after)<=40 and not has_sub:
        safe.append(rec)
    else:
        warn.append(rec)
print('安全尾部【答案】',len(safe))
for s in safe: print(s)
print('--- 其余待核',len(warn))
db.close()

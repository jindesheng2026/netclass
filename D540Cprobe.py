# -*- coding: utf-8 -*-
import os,sys,sqlite3,re
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
LEAD=['【答案】','【分析】','【详解】','【思路点拨】','【思路分析】','【名师详解】','【解题过程】','【解答】','【解析】','【考点】','【点评】','【名师点睛】']
db=sqlite3.connect(r'file:%s?mode=ro'%config.DB_PATH,uri=True); db.row_factory=sqlite3.Row
rows=db.execute("SELECT id,resource_id rid,qtype,has_answer,stem,analysis,answer FROM questions WHERE pickable=1").fetchall()
c=[]; tagset={}
for r in rows:
    stem=r['stem'] or ''; ana=(r['analysis'] or '').strip()
    if not ana: continue
    if any(t in stem for t in LEAD):
        c.append(r)
        for m in re.findall(r'【[^】]{0,12}】',stem): tagset[m]=tagset.get(m,0)+1
print('C档',len(c))
print('标签种类:',sorted(tagset.items(),key=lambda x:-x[1]))
for r in c[:6]:
    stem=r['stem'] or ''
    pos=sorted([(stem.find(t),t) for t in LEAD if stem.find(t)>=0])
    i,tag=(pos[0] if pos else (-1,'?'))
    print('='*55)
    print(f"#{r['id']} rid{r['rid']} [{r['qtype']}] 标签@{i}/{len(stem)}")
    print('STEM:',repr(stem[:140]))
    print('ANA :',repr((r['analysis'] or '')[:80]))
db.close()

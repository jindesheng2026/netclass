# -*- coding: utf-8 -*-
import os,sys,sqlite3,re
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
# 独立页眉行模式: 公司/机构/卷名横幅, 不含小问(1)(2)、不含选项 A-D、不含题干问句
ORG=re.compile(r'(有限公司|教育科技|学而思|培优|作业帮|新东方|猿辅导|高途|掌门一对一|学而思培优|名校|真题试卷|教学质量检测|期中|期末|月考|模拟|中考|高考|真题|解析版|教师版|学生版)')
OPT=re.compile(r'^\s*[A-D][\.．、\)）]')
SUB=re.compile(r'[（(]\s*[0-9一二三四五六七八九十]+\s*[）)]')
db=sqlite3.connect(r'file:%s?mode=ro'%config.DB_PATH,uri=True); db.row_factory=sqlite3.Row
rows=db.execute("SELECT id,resource_id rid,stem,analysis FROM questions WHERE pickable=1").fetchall()
hit=[]
for r in rows:
    lines=(r['stem'] or '').split('\n')
    bad=[]
    for ln in lines:
        s=ln.strip()
        if not s: continue
        if ORG.search(s) and not OPT.match(s) and not SUB.search(s) and len(s)<40:
            bad.append(s)
    if bad: hit.append((r['id'],r['rid'],bad,len(lines)))
print('命中题',len(hit))
for h in hit[:25]:
    print('='*50,f"#{h[0]} rid{h[1]} 行{h[3]}"); print('  BAD:',h[2])
db.close()

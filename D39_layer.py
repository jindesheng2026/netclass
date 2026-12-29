# -*- coding: utf-8 -*-
import os, sys, csv, re, sqlite3
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
rows=list(csv.DictReader(open(os.path.join(ROOT,'scratch','D39','D39_abs_lost2.csv'),encoding='utf-8-sig')))
DIR=['<0','>0','< b','<b','> a','>a','第三象限','第二象限','第一象限','第四象限','数轴上','左边','右边','异号','a <','b <','x <','y <','a >','b >','x >','y >']
con=sqlite3.connect('file:%s?mode=ro'%config.DB_PATH, uri=True); con.row_factory=sqlite3.Row
hi=[]; lo=[]
for r in rows:
    qid=int(r['qid']); q=con.execute("SELECT stem,answer,analysis,images FROM questions WHERE id=?",(qid,)).fetchone()
    stem=q['stem'] or ''; ans=q['answer'] or ''; ana=q['analysis'] or ''
    dir_hit=any(k in stem for k in DIR)
    ans_bad=len(ans)<2 or ('页' in ans) or ('分层练习' in ans) or ('解析版' in ans)
    if dir_hit or ans_bad:
        lo.append((qid,r['rid'],'方向限定' if dir_hit else '答案脏',stem[:50]))
    else:
        hi.append((qid,r['rid'],stem[:50],ans[:20]))
print('高置信(纯赋值,答案正常)',len(hi))
print('低置信(方向限定/答案脏)',len(lo))
print('--- 低置信 ---')
for x in lo: print(x)
con.close()
import json
json.dump({'hi':hi,'lo':lo},open(os.path.join(ROOT,'scratch','D39','D39_abs_layer.json'),'w',encoding='utf-8'),ensure_ascii=False,indent=1)

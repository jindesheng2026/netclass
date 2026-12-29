# -*- coding: utf-8 -*-
"""D39 竖线丢失收紧: 解析 L=±N 且 N 与题干 L=N 数值相等, 才认定 |L|=N 竖线丢失。"""
import os, sys, sqlite3, re, csv
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
con=sqlite3.connect('file:%s?mode=ro'%config.DB_PATH, uri=True); con.row_factory=sqlite3.Row
EX={1203066,1202862,1048129,143400,807060}
rows=con.execute("SELECT id,resource_id,stem,analysis,answer FROM questions WHERE analysis LIKE '%±%'").fetchall()
out=[]
for r in rows:
    stem=r['stem'] or ''; ana=r['analysis'] or ''
    if r['id'] in EX or '±' in stem or '|' in stem: continue
    # 题干 L=N
    stemv={}
    for L,N in re.findall(r'\b([a-zA-Z])\s*=\s*(\d+)', stem):
        stemv[L]=int(N)
    # 解析 L=±N
    hit=False
    for L,N in re.findall(r'([a-zA-Z])\s*=\s*±\s*(\d+)', ana):
        if L in stemv and stemv[L]==int(N):
            hit=True; break
    if hit:
        out.append((r['id'],r['resource_id'],stem[:70].replace('\n',' '),ana[:140].replace('\n',' '),r['answer'][:30]))
print('收紧后候选',len(out))
with open(os.path.join(ROOT,'scratch','D39','D39_abs_lost2.csv'),'w',encoding='utf-8-sig',newline='') as f:
    w=csv.writer(f); w.writerow(['qid','rid','stem','ana','answer'])
    w.writerows(out)
con.close()

# -*- coding: utf-8 -*-
import sqlite3, os, sys, re, csv, json
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
db=sqlite3.connect(r'file:%s?mode=ro'%config.DB_PATH,uri=True)
rows=db.execute("""SELECT id,resource_id,stem,options,answer,analysis,has_answer,images,qtype FROM questions WHERE txt_reason LIKE '%选项空壳%' ORDER BY id""").fetchall()
MARK=re.compile(r'(?:^|\s)([ABCD])(?=\s)')
def marks_of(stem):
    seq=[m.group(1) for m in MARK.finditer(stem or '')]
    return sorted(set(seq))
def concl(ana):
    s=set()
    for m in re.finditer(r'(?:故本题选|故选|答案选|答案为|故答案为)\s*([ABCD])',ana): s.add(m.group(1))
    for m in re.finditer(r'([ABCD])\s*符合题意',ana): s.add(m.group(1))
    return s
PAGE=re.compile(r'\d\s*/\s*\d+'); WATER=re.compile(r'讯\s*资|圳\s*深|深\s*圳')
out=[]
for r in rows:
    q,rid,stem,opts,ans,ana,ha,imgs,qt=r
    um=marks_of(stem)
    if len(um)>=4: emb='EMBED_内嵌对照表'
    elif len(um)>=2: emb='PART_部分内嵌'
    else: emb='SHELL_纯空壳'
    if not ha: sub='缺答案留档'
    elif not (ana and ana.strip()): sub='缺解析留档'
    elif ans and ans in concl(ana): sub='解析一致候选(待回源归位)'
    elif ans and concl(ana) and ans not in concl(ana): sub='答案解析矛盾留档'
    else: sub='解析无结论留档'
    dirty=[]
    if PAGE.search(stem or ''): dirty.append('页码')
    if WATER.search(stem or ''): dirty.append('水印')
    out.append(dict(qid=q,rid=rid,qtype=qt,ha=ha,ans=ans or '',emb=emb,sub=sub,dirty=';'.join(dirty),stem=(stem or '')[:70].replace('\n','|')))
from collections import Counter
print(Counter(x['emb'] for x in out))
print(Counter(x['sub'] for x in out))
os.makedirs(r'E:\jin\netclass\scratch\D24',exist_ok=True)
with open(r'E:\jin\netclass\scratch\D24\D24_分层.csv','w',newline='',encoding='utf-8-sig') as f:
    w=csv.DictWriter(f,fieldnames=['qid','rid','qtype','ha','ans','emb','sub','dirty','stem']); w.writeheader(); w.writerows(out)
print("合计",len(out),"-> D24_分层.csv")
db.close()

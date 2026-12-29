# -*- coding: utf-8 -*-
import sqlite3, os, sys, re, csv
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
db=sqlite3.connect(r'file:%s?mode=ro'%config.DB_PATH,uri=True)
rows=list(csv.DictReader(open(r'E:\jin\netclass\scratch\D24\D24_候选明细.csv',encoding='utf-8-sig')))
MARK=re.compile(r'(?:^|\s)([ABCD])(?=\s)')
def split_opts(stem):
    marks=[(m.group(1),m.start(),m.end()) for m in MARK.finditer(stem)]
    seq=[]; expect='ABCD'
    for mk in marks:
        if expect and mk[0]==expect[0]: seq.append(mk); expect=expect[1:]
    if len(seq)!=4: return None
    return [stem[seq[i][2]:(seq[i+1][1] if i+1<4 else len(stem))].strip() for i in range(4)]
def concl(ana):
    s=set()
    for m in re.finditer(r'(?:故本题选|故选|答案选|答案为|故答案为)\s*([ABCD])',ana): s.add(m.group(1))
    for m in re.finditer(r'([ABCD])\s*符合题意',ana): s.add(m.group(1))
    return s
PAGE=re.compile(r'\d\s*/\s*\d+')
WATER=re.compile(r'讯\s*资|资\s*讯|圳\s*深|深\s*圳')
# 列切断：option 内出现 短标签(2-6字) 把前后汉字分开，如「全国 科学立法 人大」
def split_col(p):
    # 标签词表（道法法治环节/权利名/学科名）
    labels=['科学立法','严格执法','公正司法','全民守法','行政违法','民事违法','刑事违法','行政处分','民事责任','刑罚处罚','名誉权','荣誉权','姓名权','财产权','受教育权','物质帮助权','劳动权','隐私权','监督权']
    hits=[l for l in labels if l in p]
    return hits
out=[]
for r in rows:
    q=int(r['qid']); d=db.execute("SELECT stem,answer,analysis FROM questions WHERE id=?",(q,)).fetchone()
    stem,ans,ana=d[0],d[1],d[2] or ''
    parts=split_opts(stem)
    if not parts: continue
    if not ana.strip(): tag='NO_ANA'
    else:
        cc=concl(ana); tag='CONSIST' if ans in cc else ('NOCONCL' if not cc else 'CONFLICT')
    dirty=[]
    for p in parts:
        if PAGE.search(p): dirty.append('PAGE')
        if WATER.search(p): dirty.append('WATER')
    out.append((q,ans,tag,';'.join(sorted(set(dirty))),parts))
from collections import Counter
print(Counter(x[2] for x in out))
print("\n=== CONSIST 且无脏标 ===")
for q,ans,tag,dirty,parts in out:
    if tag=='CONSIST' and not dirty:
        lab=[split_col(p) for p in parts]
        print(f"#{q} {ans} 标签切={[x for x in lab if x]}")
db.close()

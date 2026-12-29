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
# 脏模式
PAGE=re.compile(r'\d\s*/\s*\d+')                 # 页码 1/18
WATER=re.compile(r'讯\s*资|资\s*讯|评|综\s*中\s*高|圳\s*深|深\s*圳')  # 水印横幅残字
GAP=re.compile(r'(?:^|\s)(?:的|溶液|反应|气体|固体|溶液|金属|单质)(?:\s|$)')  # 化学式占位空缺
def dirty(p):
    tags=[]
    if PAGE.search(p): tags.append('PAGE')
    if WATER.search(p): tags.append('WATER')
    if re.search(r'[A-Za-z₀-₉]\s+[一-龥]',p) and re.search(r'(?:浓|稀|适量)\s+的?\s*(?:洗气|溶液)',p): tags.append('GAP')
    if len(p)<2: tags.append('SHORT')
    return tags
keep=[]; drop=[]
for r in rows:
    q=int(r['qid']); d=db.execute("SELECT stem,answer,analysis FROM questions WHERE id=?",(q,)).fetchone()
    stem,ans,ana=d[0],d[1],d[2] or ''
    parts=split_opts(stem)
    if not parts: continue
    if r['tag']=='NO_ANA': drop.append((q,'NO_ANA',[])); continue
    dt=[]
    for p in parts: dt+=dirty(p)
    if dt: drop.append((q,'+'.join(sorted(set(dt))),parts))
    else: keep.append((q,ans,r['tag'],parts))
print("干净候选",len(keep)," 排除",len(drop))
from collections import Counter
print("排除因",Counter(x[1] for x in drop))
for q,ans,tag,p in keep:
    print(f"#{q} {ans} {tag} | A:{p[0][:28]} B:{p[1][:28]} C:{p[2][:28]} D:{p[3][:28]}")
db.close()

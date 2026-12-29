# -*- coding: utf-8 -*-
import sqlite3, os, sys, re, csv
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
db=sqlite3.connect(r'file:%s?mode=ro'%config.DB_PATH,uri=True)
rows=list(csv.DictReader(open(r'E:\jin\netclass\scratch\D24\D24_分层.csv',encoding='utf-8-sig')))
emb=[r for r in rows if r['cat']=='EMBED_四选项内嵌' and r['ans'] in ('A','B','C','D')]
MARK=re.compile(r'(?:^|\s)([ABCD])(?=\s)')
def split_opts(stem):
    marks=[(m.group(1),m.start(),m.end()) for m in MARK.finditer(stem)]
    seq=[]; expect='ABCD'
    for mk in marks:
        if expect and mk[0]==expect[0]: seq.append(mk); expect=expect[1:]
    if len(seq)!=4: return None
    return [stem[seq[i][2]:(seq[i+1][1] if i+1<4 else len(stem))].strip() for i in range(4)]
CONC=re.compile(r'(?:故选|答案选|答案为|故答案为|选\s*)([ABCD])|[ABCD][、，,].{0,12}(?:符合题意|正确|不合题意|错误|不成立)')
match=0; mismatch=[]; noana=0; nofunc=0
for r in emb:
    q=int(r['qid']); d=db.execute("SELECT stem,answer,analysis FROM questions WHERE id=?",(q,)).fetchone()
    stem,ans,ana=d[0],d[1],d[2] or ''
    parts=split_opts(stem)
    if not parts: continue
    if any(len(p)<2 for p in parts): continue
    if not ana.strip(): noana+=1; continue
    # 解析结论字母
    concl=set(CONC.findall(ana))
    concl={x for t in concl for x in t if x}
    if not concl: nofunc+=1; continue
    if ans in concl: match+=1
    else: mismatch.append((q,ans,sorted(concl)))
print("解析一致",match," 解析无结论词",nofunc," 无解析",noana)
print("不一致",len(mismatch))
for x in mismatch[:20]: print("  ",x)
db.close()

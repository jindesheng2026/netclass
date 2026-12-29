# -*- coding: utf-8 -*-
import sqlite3, os, sys, re, csv, collections
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
db=sqlite3.connect(r'file:%s?mode=ro'%config.DB_PATH,uri=True)
rows=db.execute("""SELECT id,resource_id,stem,options,answer,analysis,has_answer FROM questions WHERE txt_reason LIKE '%选项空壳%' ORDER BY id""").fetchall()
# 独立标号 A/B/C/D：前空格/开头，标号后空格+正文
def marks(stem):
    return re.findall(r'(?:^|\s)([ABCD])(?=\s+[一-龥A-Za-z0-9“"（(])',stem or '')
cat=collections.Counter(); out=[]
for r in rows:
    stem=r[2] or ''
    mk=marks(stem); uniq=sorted(set(mk))
    if len(uniq)>=4: c='EMBED_四选项内嵌'
    elif len(uniq)>=2: c='PART_部分内嵌'
    else: c='SHELL_纯空壳'
    cat[c]+=1
    out.append(dict(qid=r[0],rid=r[1],ha=r[6],ans=r[4] or '',cat=c,marks=''.join(uniq),stem=stem[:80].replace('\n','|')))
for k,v in sorted(cat.items()): print(v,k)
print("合计",len(out))
# EMBED 有答案清单
emb=[x for x in out if x['cat']=='EMBED_四选项内嵌']
print("EMBED 有答案",[x['qid'] for x in emb if x['ans']])
os.makedirs(r'E:\jin\netclass\scratch\D24',exist_ok=True)
with open(r'E:\jin\netclass\scratch\D24\D24_分层.csv','w',newline='',encoding='utf-8-sig') as f:
    w=csv.DictWriter(f,fieldnames=['qid','rid','ha','ans','cat','marks','stem']); w.writeheader()
    for x in out: w.writerow(x)
db.close()

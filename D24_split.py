# -*- coding: utf-8 -*-
import sqlite3, os, sys, re, csv, json
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
db=sqlite3.connect(r'file:%s?mode=ro'%config.DB_PATH,uri=True)
rows=list(csv.DictReader(open(r'E:\jin\netclass\scratch\D24\D24_分层.csv',encoding='utf-8-sig')))
emb=[r for r in rows if r['cat']=='EMBED_四选项内嵌' and r['ans'] in ('A','B','C','D')]
# 标号位置：独立 A/B/C/D 后接空格+正文
MARK=re.compile(r'(?:^|\s)([ABCD])(?=\s)')
def split_opts(stem):
    # 找四个标号位置
    marks=[(m.group(1),m.start(),m.end()) for m in MARK.finditer(stem)]
    # 只保留 A B C D 顺序出现
    seq=[]; expect='ABCD'
    for mk in marks:
        if expect and mk[0]==expect[0]:
            seq.append(mk); expect=expect[1:]
    if len(seq)!=4: return None
    parts=[]
    for i,(L,s,e) in enumerate(seq):
        end=seq[i+1][1] if i+1<4 else len(stem)
        parts.append(stem[e:end].strip())
    return parts
ok=[]; bad=[]
for r in emb:
    q=int(r['qid']); d=db.execute("SELECT stem,answer,analysis FROM questions WHERE id=?",(q,)).fetchone()
    stem,ans,ana=d[0],d[1],d[2] or ''
    parts=split_opts(stem)
    if not parts: bad.append((q,'SPLIT_FAIL')); continue
    empt=[i for i,p in enumerate(parts) if len(p)<2]
    # 空缺符：纯空格/的/占位
    gap=[i for i,p in enumerate(parts) if re.search(r'^\s*的?\s*$',p) or '  ' in p and len(p)<6]
    if empt or gap: bad.append((q,'EMPTY'+str(empt+gap)))
    elif not ana.strip(): bad.append((q,'NO_ANA'))
    else: ok.append((q,ans,parts))
print("可切校验通过",len(ok)," 存疑",len(bad))
for b in bad[:30]: print("  BAD",b)
print("---样例---")
for q,ans,p in ok[:10]:
    print(f"#{q} ans={ans}")
    for i,x in enumerate(p): print(f"   { 'ABCD'[i]}: {x[:50]}")
db.close()

# -*- coding: utf-8 -*-
import sqlite3, os, sys, re, csv, collections
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
rows=list(csv.DictReader(open(r'E:\jin\netclass\scratch\D25\D25_分层.csv',encoding='utf-8-sig')))
db=sqlite3.connect(r'file:%s?mode=ro'%config.DB_PATH,uri=True)
PAGE=re.compile(r'分层练习|解析版|学生版|教师版|^\s*页\s|\d\s*/\s*\d+\s*页|【知识点】|【点睛】|【分析】|【点评】|【详解】')
KN=re.compile(r'【知识点】|不唯一|分别代入|验证即可|根据题意列式|代入关系式')
def bad_signal(ans,stem):
    s=[]
    if PAGE.search(ans): s.append('PAGE/知识点标题')
    if KN.search(ans): s.append('知识点话术')
    # 残片：小问标记后无值
    if re.search(r'[（(]\d[）)]\s*[²³]?\s*(?:\n|$|或|．|\.)',ans): s.append('小问残片')
    # 符号塌陷：孤立 ³/²/分数线 悬空
    if re.search(r'[³²]\s*$',ans.strip()): s.append('符号塌陷尾')
    return s
cnt=collections.Counter(); clean=[]
for r in rows:
    if r['cat']!='LONG_在位候选': continue
    d=db.execute("SELECT stem,answer FROM questions WHERE id=?",(int(r['qid']),)).fetchone()
    bs=bad_signal(d[1],d[0])
    if bs: cnt[';'.join(sorted(set(bs)))]+=1
    else: clean.append(r['qid'])
print("坏信号分布",cnt)
print("无明确坏信号",len(clean))
db.close()

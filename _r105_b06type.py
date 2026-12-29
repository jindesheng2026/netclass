# -*- coding: utf-8 -*-
"""B06 乱码分型：统计在池题乱码字符族，区分可规则重组 vs 真缺字。"""
import sqlite3, os, csv, re, datetime
from collections import Counter
ROOT=r'E:\jin\netclass'; DB=os.path.join(ROOT,'data','app.db')
EXP=os.path.join(ROOT,'data','export'); TODAY=datetime.date.today().strftime('%Y%m%d')
DET=os.path.join(EXP,f'_r105_G7病害明细_{TODAY}.csv')
b06={int(r['题目id']) for r in csv.DictReader(open(DET,encoding='utf-8-sig')) if r['在池']=='是' and r['桶码']=='B06_乱码残文'}
con=sqlite3.connect(DB); con.row_factory=sqlite3.Row
GREEK=re.compile(r'[íìîï]')          # 大括号/上下标残族
FFFD=re.compile(r'�|Ä|£|ý|þ')          # 真缺字/不可映
STAR=re.compile(r'[Å∗]')               # 新定义符号
buck=Counter(); rows=[]
for qid in b06:
    r=con.execute("SELECT resource_id,seq,qtype,stem,answer,analysis FROM questions WHERE id=?",(qid,)).fetchone()
    t=(r['stem'] or '')+(r['answer'] or '')+(r['analysis'] or '')
    g=bool(GREEK.search(t)); f=bool(FFFD.search(t)); s=bool(STAR.search(t))
    if f: buck['真缺字FFFD/Ä/£']+=1; tag='FFFD'
    elif g and s: buck['大括号族+新定义符号']+=1; tag='GREEK+STAR'
    elif g: buck['大括号/上下标族(可重组)']+=1; tag='GREEK'
    elif s: buck['仅新定义符号']+=1; tag='STAR'
    else: buck['其他']+=1; tag='OTHER'
    rows.append((qid,r['resource_id'],r['seq'],r['qtype'],tag))
print('B06 在池', len(b06))
for k,v in buck.most_common(): print(f'  {k}: {v}')
out=os.path.join(EXP,f'_r105_B06分型_{TODAY}.csv')
with open(out,'w',newline='',encoding='utf-8-sig') as f:
    w=csv.writer(f); w.writerow(['id','rid','seq','qtype','乱码族'])
    for x in rows: w.writerow(x)
con.close(); print(out)

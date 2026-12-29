# -*- coding: utf-8 -*-
"""全库摸底: 解析错挂他题强信号 —— 解析含方程组花括号碎片 / 题干不存在的单字母变量。
只读, 不写库。"""
import os, sys, sqlite3, re
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
con=sqlite3.connect('file:%s?mode=ro'%config.DB_PATH, uri=True)
# 护栏豁免
EX={1203066,1202862,1048129,143400,807060}
rows=con.execute("""SELECT id,resource_id,stem,analysis FROM questions
 WHERE analysis IS NOT NULL AND analysis<>'' AND pickable=1""").fetchall()
print('在池带解析题',len(rows))
BRACE=re.compile(r'\{\s*[a-z]\s*=')  # {m=1 方程组碎片
var=re.compile(r'[a-z]')
sig=[]
for qid,rid,stem,ana in rows:
    if qid in EX: continue
    if BRACE.search(ana or ''):
        sig.append((qid,rid,1,stem[:40],ana[:60]))
print('解析含 {字母= 方程组花括号碎片:',len(sig))
for x in sig[:25]:
    print('  #%s rid%s | %s'%(x[0],x[1],x[3]))
con.close()

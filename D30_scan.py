# -*- coding: utf-8 -*-
import sqlite3, os, sys, re
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
db=sqlite3.connect(r'file:%s?mode=ro'%config.DB_PATH,uri=True); db.row_factory=sqlite3.Row
# 已有 ^() 写法样本
print('--- 库内 ^( 写法样本 ---')
n=0
for q in db.execute("SELECT id,stem FROM questions WHERE stem LIKE '%^(%' LIMIT 8"):
    print('  #%d %s'%(q['id'],q['stem'][:70])); n+=1
# 缺括号指数多项式：x^ 后字母+上标/数字 再接 −+ 数字，且无 ^(
pat=re.compile(r'[a-zA-Z]\^[a-zA-Z][²³¹⁰\d]?\s*[−−-]\d')
hit=[]
for q in db.execute("SELECT id,resource_id,qtype,stem,answer,pickable FROM questions WHERE pickable=1"):
    s=q['stem'] or ''
    if pat.search(s) and '^(' not in s:
        hit.append(q)
print('\n缺括号指数多项式在池候选',len(hit))
for q in hit[:25]:
    print('  #%d rid%s ans=%s | %s'%(q['id'],q['resource_id'],q['answer'],(q['stem'] or '')[:75]))
db.close()

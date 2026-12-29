# -*- coding: utf-8 -*-
import sqlite3, os, sys, re, json
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
db=sqlite3.connect(r'file:%s?mode=ro'%config.DB_PATH,uri=True)
db.row_factory=sqlite3.Row
q=db.execute("SELECT * FROM questions WHERE id=1729264").fetchone()
stem=q['stem']; ana=q['analysis']
# 题干粘连：2x+y+3z=5 后直接接 3x−y−2z=1
new_stem=stem.replace('2x+y+3z=53x−y−2z=1','2x+y+3z=5；3x−y−2z=1')
# 解析两处粘连：=5① 后接 3x
new_ana=ana.replace('2x+y+3z=5①3x−y−2z=1②','2x+y+3z=5①；3x−y−2z=1②')
print('STEM 改前:',stem)
print('STEM 改后:',new_stem)
print('-'*80)
print('ANA 改前:',ana)
print('-'*80)
print('ANA 改后:',new_ana)
print('-'*80)
print('题干变更:',stem!=new_stem,' 解析变更:',ana!=new_ana)
print('答案:',q['answer'],' 选项:',q['options'])
db.close()

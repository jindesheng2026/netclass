# -*- coding: utf-8 -*-
import sqlite3, os, sys, re
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
db=sqlite3.connect(r'file:%s?mode=ro'%config.DB_PATH,uri=True)
db.row_factory=sqlite3.Row
# 粘连模式：等式右端数字/字母/右括号后紧跟变量 x/y/z 开头的新方程（中间无分隔符）
# 形如  =53x   =14x  =0x  （方程尾数值后直接接新方程变量）
pat=re.compile(r'=\s*[0-9\-–﹣.]+\s*[xyz]\s*[=≤≥≠]')
rows=[]
for q in db.execute("SELECT id,resource_id,qtype,stem,analysis,pickable,txt_bad FROM questions"):
    hit=0
    for f in (q['stem'] or '',q['analysis'] or ''):
        if pat.search(f): hit+=1
    if hit: rows.append((q['id'],q['resource_id'],q['qtype'],q['pickable'],q['txt_bad'],hit,(q['stem'] or '')[:80]))
print('粘连粗估题数',len(rows))
from collections import Counter
rc=Counter(r[1] for r in rows)
print('涉及卷数',len(rc),' top卷:',rc.most_common(10))
print('在池pick=1:',sum(1 for r in rows if r[3]==1),' txt_bad=1:',sum(1 for r in rows if r[4]==1))
for r in rows[:25]: print(r)
db.close()

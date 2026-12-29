# -*- coding: utf-8 -*-
"""D39 错挂候选收紧: 选择题题干 × 解析他题解答结构。只读。"""
import os, sys, sqlite3, re, csv
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
EX={1203066,1202862,1048129,143400,807060}
VARS=set('xyzmnpqrstuvabcdefghk')
con=sqlite3.connect('file:%s?mode=ro'%config.DB_PATH, uri=True); con.row_factory=sqlite3.Row
rows=con.execute("""SELECT id,resource_id,stem,options,answer,analysis FROM questions
 WHERE analysis IS NOT NULL AND analysis<>'' AND pickable=1""").fetchall()
BRACE=re.compile(r'\{\s*([a-z])\s*=')
def varset(t):
    if not t: return set()
    return set(m.group(1) for m in re.finditer(r'(?<![A-Za-z])([a-z])(?![A-Za-z])',t) if m.group(1) in VARS)

CHOICE_HINT=re.compile(r'下列|正确的是|错误的是|个数|定义|是（）|是\(\)|成立的是|变形|方程是|不等式是')
SOLVE=re.compile(r'答：|解得|方程组的解|解得：|故答案为|设.{0,6}x|设.{0,6}y')

strong=[]; weak=[]
for q in rows:
    if q['id'] in EX: continue
    ana=q['analysis'] or ''; stem=q['stem'] or ''; opts=q['options'] or ''
    if not BRACE.search(ana): continue
    sv=varset(stem); ov=varset(opts); av=varset(ana)
    leak=av-sv-ov
    if not leak: continue
    is_choice = (opts not in ('[]','',None)) and bool(CHOICE_HINT.search(stem))
    has_solve = bool(SOLVE.search(ana))
    # 解析含完整方程组求解(大括号解 + 答句)
    has_sys = bool(re.search(r'\{?\s*[a-z]\s*=\s*-?\d',ana)) and ('解得' in ana or '方程组的解' in ana or '答：' in ana)
    rec=(q['id'],q['resource_id'],''.join(sorted(leak)),stem[:36],opts[:40],ana[:80])
    if is_choice and has_solve and has_sys:
        strong.append(rec)
    else:
        weak.append((is_choice,has_solve,has_sys)+rec)
print('强错挂候选(选择题+他题解答结构):',len(strong))
print('其余弱候选:',len(weak))
# 弱候选结构统计
from collections import Counter
c=Counter((w[0],w[1],w[2]) for w in weak)
print('弱候选 (choice,solve,system) 分布:',dict(c))
os.makedirs(os.path.join(ROOT,'scratch','D39'),exist_ok=True)
with open(os.path.join(ROOT,'scratch','D39','D39_mismatch_strong.csv'),'w',encoding='utf-8-sig',newline='') as f:
    w=csv.writer(f); w.writerow(['qid','rid','leak','stem','opts','ana'])
    for s in strong: w.writerow(s)
for s in strong[:30]: print('  #%s rid%s [%s] | %s'%(s[0],s[1],s[2],s[3]))
con.close()

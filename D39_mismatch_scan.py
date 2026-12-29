# -*- coding: utf-8 -*-
"""D39 方程组概念题解析错挂精扫: 变量名精细比对。只读。
题干方程组 -> 摘出正常; 解析出现题干未出现数学变量 -> 错挂候选。"""
import os, sys, sqlite3, re, csv, collections
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
EX={1203066,1202862,1048129,143400,807060}
# 常见数学变量(排除选项标号 a,b,c,d 作为选项? 选项标号在 options 里单独提取)
VARS=set('xyzmnpqrstuvabcdefghk')
con=sqlite3.connect('file:%s?mode=ro'%config.DB_PATH, uri=True); con.row_factory=sqlite3.Row
rows=con.execute("""SELECT id,resource_id,stem,options,analysis FROM questions
 WHERE analysis IS NOT NULL AND analysis<>'' AND pickable=1""").fetchall()
print('在池带解析题',len(rows))

BRACE=re.compile(r'\{\s*([a-z])\s*=')
def varset(t):
    if not t: return set()
    # 单字母变量: 前后为非字母(避免单词内字母)
    return set(m.group(1) for m in re.finditer(r'(?<![A-Za-z])([a-z])(?![A-Za-z])',t) if m.group(1) in VARS)

A=[]; NORM=[]; NOHIT=0
for q in rows:
    if q['id'] in EX: continue
    ana=q['analysis'] or ''; stem=q['stem'] or ''; opts=q['options'] or ''
    if not BRACE.search(ana): continue
    sv=varset(stem); ov=varset(opts); av=varset(ana)
    brace_vars=set(BRACE.findall(ana))
    # 题干是否方程组: 题干含花括号方程组 或 两个及以上联立等式
    stem_eq=len(re.findall(r'[=＝]',stem))
    stem_sys = bool(re.search(r'\{\s*[a-z]\s*=',stem)) or (stem_eq>=2 and len(sv)>=2)
    # 解析变量中题干+选项都没出现的
    leak=av - sv - ov
    # 花括号内变量不在题干
    brace_leak=brace_vars - sv - ov
    if stem_sys:
        NORM.append((q['id'],q['resource_id'],stem[:38],ana[:50]))
    elif leak or brace_leak:
        A.append((q['id'],q['resource_id'],''.join(sorted(leak)),''.join(sorted(brace_leak)),stem[:38],ana[:70]))
    else:
        NOHIT+=1
print('题干本身方程组(正常摘出):',len(NORM))
print('错挂候选(解析泄漏题干未出现变量):',len(A))
print('其余碎片:',NOHIT)
os.makedirs(os.path.join(ROOT,'scratch','D39'),exist_ok=True)
with open(os.path.join(ROOT,'scratch','D39','D39_mismatch_A.csv'),'w',encoding='utf-8-sig',newline='') as f:
    w=csv.writer(f); w.writerow(['qid','rid','leak_var','brace_leak','stem','ana'])
    for a in A: w.writerow(a)
with open(os.path.join(ROOT,'scratch','D39','D39_mismatch_norm.csv'),'w',encoding='utf-8-sig',newline='') as f:
    w=csv.writer(f); w.writerow(['qid','rid','stem','ana'])
    for n in NORM: w.writerow(n)
for a in A[:25]: print('  #%s rid%s leak[%s] br[%s] | %s'%(a[0],a[1],a[2],a[3],a[4]))
con.close()

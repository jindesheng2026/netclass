# -*- coding: utf-8 -*-
import os, sys, sqlite3, re, csv, json
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
OUT=r'E:\jin\netclass\scratch\D39'
# 概念/辨析选择题题干信号词
CONCEPT=['下列','属于','的是','个数','性质','定义','判断','错误的是','正确的是','下列各式','变形','分类','说法正确','说法错误','不属于']
# 解析方程组应用建模信号
MODEL=['设','根据题意','列方程组','解得','代入','根据题意列','由题意得','设该','设每','设甲','设乙','设两']
BRACE=re.compile(r'\{[a-z]\s*=')
VAR=re.compile(r'\b([a-z])\b')
con=sqlite3.connect('file:%s?mode=ro'%config.DB_PATH, uri=True)
rows=con.execute("SELECT id,resource_id,seq,qtype,stem,options,analysis,answer FROM questions WHERE analysis IS NOT NULL AND length(analysis)>10").fetchall()
L1=[]; L2=[]; 
for qid,rid,seq,qtype,stem,opts,ana,ans in rows:
    stem=stem or ''; ana=ana or ''
    if not BRACE.search(ana): continue
    concept=any(k in stem for k in CONCEPT)
    model=any(k in ana for k in MODEL)
    # 题干本身是应用题则不算概念题
    app=any(k in stem for k in ['设','甲乙','工人','速度','价格','购买','两人','两数','行程','路程','票价','分配','生产','加工','运输'])
    if concept and model and not app:
        L1.append((qid,rid,seq,qtype,ans,stem,ana))
    elif concept and model:
        L2.append((qid,rid,seq,qtype,ans,stem,ana))
print('L1 强候选(概念选择+方程组应用解析, 题干非应用):',len(L1))
print('L2 中候选(题干含应用词但概念词并存):',len(L2))
def dump(fn,data):
    with open(os.path.join(OUT,fn),'w',encoding='utf-8-sig',newline='') as f:
        w=csv.writer(f); w.writerow(['qid','rid','seq','qtype','answer','stem','ana'])
        for r in data: w.writerow([r[0],r[1],r[2],r[3],r[4],r[5][:200],r[6][:300]])
dump('D39c_L1.csv',L1); dump('D39c_L2.csv',L2)
con.close()

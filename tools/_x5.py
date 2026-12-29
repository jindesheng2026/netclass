# -*- coding: utf-8 -*-
import sqlite3, json, csv
c=sqlite3.connect(r'E:\jin\netclass\data\app.db',timeout=180); c.text_factory=str; cur=c.cursor()
FIX=[
 (1942119,'fill',
  '关于 x 的方程 (x-3)/(x+1) - (mx)/(x²-1) = 1 的解为正整数，整数 m 的值为　．',
  None,'-3或-2',
  '去分母，方程两边同乘 (x+1)(x-1)，得 (x-3)(x-1)-mx = x²-1，整理得 (m+4)x = 4．当 m ≠ -4 时，x = 4/(m+4)．由方程的解为正整数，得 m+4 = 1、2 或 4，即 m = -3、-2 或 0．又 x ≠ 1 且 x ≠ -1，当 m = 0 时 x = 1，不合题意，舍去；当 m = -3 时 x = 4，当 m = -2 时 x = 2，均符合题意．故 m = -3 或 -2．'),
 (1942111,'choice',
  '如果把分式 (a+b)/(ab) 中的 a，b 同时扩大为原来的 3 倍，那么该分式的值（）',
  json.dumps(['不变','缩小到原来的 1/3','缩小到原来的 1/9','扩大到原来的 3 倍'],ensure_ascii=False),'C',
  '本题考查分式的基本性质．分别用 3a、3b 代换原分式中的 a、b，得 (3a+3b)/(3a×3b) = (3(a+b))/(9ab) = (1/3)·(a+b)/(ab)，即新分式的值缩小到原来的 1/3．故选：C．'),
 (1942115,'fill',
  '若分式 1/(x-5) 有意义，则 x 的取值范围是　．',
  None,'x ≠ 5',
  '由分式有意义的条件，分母不为零，得 x-5 ≠ 0，解得 x ≠ 5．故答案为：x ≠ 5．'),
 (1942116,'fill',
  '已知 y = √(4x-2) + √(2-4x) + 2，那么 4x+y =　．',
  None,'4',
  '由二次根式有意义的条件得 4x-2 ≥ 0 且 2-4x ≥ 0，故 4x-2 = 0，x = 1/2，此时 y = 2，所以 4x+y = 2+2 = 4．故答案为：4．'),
 (1942123,'solve',
  '解分式方程：(x-3)/(x-2) + 1 = 3/(2-x)',
  None,'x = 1',
  '方程两边同乘以 (x-2)，得 x-3 + (x-2) = -3，解得 x = 1．检验：当 x = 1 时，x-2 = 1-2 ≠ 0，所以 x = 1 是原方程的解．故原方程的解是 x = 1．'),
]
log=[]
for qid,qt,stem,opts,ans,ana in FIX:
    old=cur.execute('select stem,options,answer,analysis from questions where id=?',(qid,)).fetchone()
    cur.execute('update questions set qtype=?,stem=?,options=coalesce(?,options),answer=?,analysis=? where id=?',
                (qt,stem,opts,ans,ana,qid))
    cur.execute("update questions set has_answer=case when trim(coalesce(answer,''))<>'' then 1 else 0 end where id=?",(qid,))
    log.append((qid,'重建','题干/选项/答案/解析',(old[0] or '')[:40],stem[:40]))
cur.execute("update questions set cond_bad=1,cond_reason='分式塌陷-公式不明且无答案',pickable=0 where id=1942124")
log.append((1942124,'出池','cond_bad=1','','公式层塌陷不可重建'))
c.commit()
with open(r'E:\jin\netclass\data\export\手工修正_题目_20261205.csv','a',newline='',encoding='utf-8-sig') as f:
    csv.writer(f).writerows(log)
print('done',len(log))
for i in (1942119,1942111,1942115,1942116,1942123):
    print(i, cur.execute('select qtype,substr(stem,1,50),answer,has_answer,pickable from questions where id=?',(i,)).fetchone())

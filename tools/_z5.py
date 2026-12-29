# -*- coding: utf-8 -*-
import sqlite3, csv, re
c=sqlite3.connect(r'E:\jin\netclass\data\app.db',timeout=180); c.text_factory=str; cur=c.cursor()
stem=('已知∠CAE 是△ABC 的一个外角，AB = AC．\n'
      '（1）尺规作图，作∠CAE 的角平分线 AD．（不写作法，保留痕迹）；\n'
      '（2）求证：AD∥BC．')
ans='（1）作图见解析；（2）证明见解析'
ana=('（1）以点 A 为圆心、任意长为半径画弧，分别交 AC、AE 于两点，再分别以这两点为圆心、'
     '大于两点间距离一半的长为半径画弧，两弧交于点 D，作射线 AD，AD 即为所求的角平分线（图略）．\n'
     '（2）证明：∵AD 平分∠CAE，∴∠DAE = 1/2 ∠CAE．\n'
     '∵AB = AC，∴∠B = ∠C．\n'
     '∵∠CAE 是△ABC 的外角，∴∠CAE = ∠B + ∠C = 2∠B，\n'
     '∴∠DAE = ∠B，∴AD∥BC．')
cur.execute('update questions set stem=?,answer=?,analysis=?,has_answer=1,qtype=? where id=1941445',(stem,ans,ana,'solve'))
n=cur.execute("update questions set pickable=0,cond_bad=1,cond_reason='答案错挂-小问丢失' where resource_id=737485 and id<>1941445").rowcount
c.commit()
with open(r'E:\jin\netclass\data\export\手工修正_题目_20261205.csv','a',newline='',encoding='utf-8-sig') as f:
    w=csv.writer(f); w.writerow([1941445,'重建','题干/答案/解析','只有导语，三个小问全缺；答案错挂他题','补全(1)(2)+证明AD∥BC'])
    w.writerow([737485,'整卷出池(7题)','pickable=0','','答案错挂+小问丢失'])
print('1941445',cur.execute('select substr(stem,1,40),answer,pickable from questions where id=1941445').fetchone())
print('同卷出池',n)
print('=== 抽检重复答案组')
for rid in (731570,35321,23955):
    for r in cur.execute('select id,stem,answer from questions where resource_id=? order by seq limit 4',(rid,)):
        print(' ',rid,r[0],'| S:',re.sub(r'\s+',' ',(r[1] or ''))[:44],'| A:',re.sub(r'\s+',' ',(r[2] or ''))[:30])

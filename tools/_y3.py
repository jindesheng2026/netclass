# -*- coding: utf-8 -*-
import sqlite3, csv
c=sqlite3.connect(r'E:\jin\netclass\data\app.db',timeout=180); c.text_factory=str; cur=c.cursor()
stem='利用计算器，比较下列各组数的大小：（1）√8，³√25；（2）8/13，(√5−1)/2．'
ans='（1）√8 < ³√25；（2）8/13 < (√5−1)/2'
ana=('（1）√8 ≈ 2.83，³√25 ≈ 2.93，∵2.93 > 2.83，∴√8 < ³√25．\n'
     '（2）8/13 ≈ 0.615，(√5−1)/2 ≈ (2.236−1)/2 = 1.236/2 = 0.618，∵0.615 < 0.618，∴8/13 < (√5−1)/2．')
cur.execute('update questions set stem=?,answer=?,analysis=?,has_answer=1 where id=1945159',(stem,ans,ana))
n=cur.execute("update questions set pickable=0,cond_bad=1,cond_reason='根号层丢失-整卷' where resource_id=737614 and id<>1945159").rowcount
c.commit()
with open(r'E:\jin\netclass\data\export\手工修正_题目_20261205.csv','a',newline='',encoding='utf-8-sig') as f:
    csv.writer(f).writerow([1945159,'重建','题干/答案/解析','根号全丢：8 ， 3 25','√8，³√25 线性化'])
    csv.writer(f).writerow([737614,'整卷出池(28题)','pickable=0','','根号层丢失，PUA3.82%'])
print('1945159',cur.execute('select substr(stem,1,40),answer,pickable from questions where id=1945159').fetchone())
print('同卷出池',n,'剩余可挑',cur.execute('select count(*) from questions where resource_id=737614 and pickable=1').fetchone())

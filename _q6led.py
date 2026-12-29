# -*- coding: utf-8 -*-
import sys, csv
sys.path.insert(0,r'E:\jin\netclass')
import db
ROWS=[
 [2130766,740103,18,'fill','括号[]丢失、分式1/3 2/3拍平、绝对值竖线丢、Q当∵、答案缺¼','重建题干+答案解析（按原卷p2/p13）'],
 [2213010,740292,20,'fill','不等式组①丢、分式(a-3)/2拍平、answer塞了(2)的解答','重建题干，answer只留（1）7，9'],
 [2130345,740079,11,'choice','题干字符错位（a∗b→乱码）、选项A/B乱、解析空','按原卷p2/p9重建'],
 [1878737,732818,15,'solve','上标拍平 x5a-3b、\\ 当∵','上标改^(...)，答案64正确（(-2^a)²=(-8)²）'],
 [2255742,732767,89,'solve','x/a 字符全丢、公式乱序','按原卷p3/p19重建'],
 [2102733,742506,23,'solve','题干是23题答案残片「279，」+图，实为22题(数轴动点)','出池'],
 [2223440,742506,23,'solve','同上（重复条，.png版）','出池'],
]
with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    print('_q6err_bak',c.execute('select count(*) from _q6err_bak').fetchone()[0])
with open(r'E:\jin\netclass\data\export\解析错误6题_修复_20261214.csv','w',newline='',encoding='utf-8-sig') as f:
    wr=csv.writer(f); wr.writerow(['题号','卷ID','题序','题型','问题','处置']); wr.writerows(ROWS)
print('台账已写')

# -*- coding: utf-8 -*-
import os, sys, sqlite3, csv
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
con=sqlite3.connect('file:%s?mode=ro'%config.DB_PATH, uri=True)

FIX=[
 (1850049,731676,'|x|=7 单值'),
 (1842914,731239,'|c|=5 相反数'),
 (1842915,731239,'|x|=5,|y|=2,|x+y|=x+y'),
 (1899190,734765,'|x|=7,|y|=4,|x+y|=x+y; 剥尾部错挂科学记数法段'),
 (2258897,731375,'|m|=5; m2→m²'),
 (1845174,731490,'|a|=3,|b|=4,a/b<0; 剥错位横幅图×2 images清空'),
 (2259458,731391,'|x|=3,|y|=2,xy>0'),
 (1872655,732677,'定点: x^(n-2) 上标还原+解析剥离他题错挂'),
]
GUARD=[(2186054,734765,'manual_block 护栏未动')]
DLOCK=[(2257464,740915,'D盘旧路径不可读留档'),
 (2133536,740988,'D盘旧路径不可读留档'),
 (2134354,741051,'D盘旧路径不可读留档'),
 (2215969,741051,'D盘旧路径不可读留档'),
 (2145835,743247,'D盘旧路径不可读留档'),
 (2145884,743248,'D盘旧路径不可读留档'),
 (2149730,743371,'D盘旧路径不可读留档'),
 (2149779,743372,'D盘旧路径不可读留档')]
FALSE=[(1838669,731035,'误报: 方向限定+答案脏'),
 (1850211,731686,'误报: m=1 代入2m² 非绝对值'),
 (1896784,734639,'误报: 直线与圆交点新定义'),
 (1901339,734812,'误报: 直线与圆交点新定义'),
 (1901997,734841,'误报: 代数式 A/B 化简'),
 (2087550,732535,'误报: |a|+|b| 型答案混乱'),
 (2136863,741317,'误报: 观察推理题 ±方程根'),
 (2176941,732447,'误报: 观察推理题'),
 (2218314,741317,'误报: 观察推理题'),
 (2142385,742305,'误报: 幂运算'),
 (2145211,742984,'误报: 题干带?残缺'),
 (2148384,743339,'误报: 分式化简代入'),
 (2148415,743340,'误报: 分式化简代入')]

os.makedirs(os.path.join(ROOT,'scratch','D39'),exist_ok=True)
with open(os.path.join(ROOT,'scratch','D39','D39_abs_dispatch.csv'),'w',encoding='utf-8-sig',newline='') as f:
    w=csv.writer(f); w.writerow(['qid','rid','bucket','note'])
    for b,rows in (('FIX',FIX),('GUARD',GUARD),('DLOCK',DLOCK),('FALSE',FALSE)):
        for qid,rid,note in rows:
            r=con.execute('SELECT stem,answer FROM questions WHERE id=?',(qid,)).fetchone()
            w.writerow([qid,rid,b,note,'' if not r else r[0][:50],'' if not r else r[1]])
con.close()
print('FIX',len(FIX),'GUARD',len(GUARD),'DLOCK',len(DLOCK),'FALSE',len(FALSE))

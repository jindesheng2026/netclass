# -*- coding: utf-8 -*-
import sys, csv
sys.path.insert(0,r'E:\jin\netclass')
import db
U={
 1268356:(u'方程 x²−2x−3=0 的一个实数根为 m，则 2022−m²+2m 的值是（）',
   u'利用一元二次方程根的定义得到 m²−2m=3，然后整体代入计算 2022−m²+2m 的值．\n'
   u'解：∵方程 x²−2x−3=0 的一个实数根为 m，\n∴m²−2m−3=0，\n∴m²−2m=3，\n'
   u'∴2022−m²+2m＝2022−3＝2019．\n故选：D．'),
 1763920:(u'甲、乙两人从同一地点出发，同向而行，甲骑自行车，乙步行．如果乙先走0.5千米，那么甲用5分钟能追上乙；如果乙先走1小时，那么甲用30分钟才能追上乙．求两人的速度．\n'
   u'设甲的速度是每小时x千米，乙的速度是每小时y千米，则可列二元一次方程组 { x−y=6 ； x−y=2y } ．',
   u'【分析】根据题意，可以列出相应的二元一次方程组，本题得以解决．\n'
   u'【解析】由题意可得 (x−y)×(5)/(60)=0.5，(x−y)×(1)/(2)=y×1，化简，得 x−y=6，x−y=2y，\n'
   u'故答案为：{ x−y=6 ； x−y=2y } ．'),
 1746717:(u'已知a，b，c为整数，且 |a−b|²⁰²¹+|c−a|²⁰²⁰＝1，则 |a−b|+|b−c|+|c−a|＝ ．',
   u'∵a、b、c为整数，且 |a−b|²⁰²¹+|c−a|²⁰²⁰＝1，\n'
   u'∴有 |a−b|＝1，|c−a|＝0 或 |a−b|＝0，|c−a|＝1，\n'
   u'①若 |a−b|＝1，|c−a|＝0，则 a＝c，|b−c|＝|b−a|＝1，\n'
   u'∴|a−b|+|b−c|+|c−a|＝1+1+0＝2，\n'
   u'②若 |a−b|＝0，|c−a|＝1，则 a＝b，c＝a±1，|b−c|＝|c−a|＝1，\n'
   u'∴|a−b|+|b−c|+|c−a|＝0+1+1＝0．\n'
   u'故答案为：0或2．'),
 1699528:(None, u'平面直角坐标系中任意一点P（x，y），关于原点的对称点是（﹣x，﹣y），即：求关于原点的对称点，横纵坐标都变成相反数．记忆方法是结合平面直角坐标系的图形记忆．\n'
   u'∵点M（﹣2，3）关于原点对称，\n∴点M（−2，3）关于原点对称的点的坐标为（2，﹣3）．\n故答案为（2，﹣3）．'),
}
with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    if not c.execute("select count(*) from sqlite_master where type='table' and name='_fix6_bak'").fetchone()[0]:
        c.execute('create table _fix6_bak as select * from questions where 0')
    log=[]
    for qid,(st,anl) in U.items():
        old=c.execute('select stem,answer,analysis from questions where id=?',[qid]).fetchone()
        c.execute('insert into _fix6_bak select * from questions where id=?',[qid])
        if st is None:
            newstem=u'（2022•泸州）点（﹣2，3）关于原点的对称点的坐标为 ______ ．'
            c.execute('update questions set stem=?,analysis=? where id=?',[newstem,anl,qid])
        else:
            c.execute('update questions set stem=?,analysis=? where id=?',[st,anl,qid])
        if qid==1763920:
            c.execute('update questions set answer=? where id=?',[u'{ x−y=6 ； x−y=2y }',qid])
        log.append([qid,(old[0] or '')[:90],(st or u'（删尾部答案）' )[:90]])
    c.commit()
    for x in log: print(' fixed',x[0],'\n   前:',x[1],'\n   后:',x[2])
    print()
    for qid in (1268356,1763920,1746717,1699528):
        r=c.execute('select stem,answer,length(analysis) from questions where id=?',[qid]).fetchone()
        print(' q%d stem=%s | ans=%s | len(anl)=%d'%(qid,(r[0] or '')[:100],(r[1] or '')[:40],r[2]))
    p=r'E:\jin\netclass\data\export\解析错误_修复_20261214.csv'
    with open(p,'w',encoding='utf-8-sig',newline='') as f:
        w=csv.writer(f); w.writerow(['qid','修前(90字)','修后(90字)']); w.writerows(log)
    print('台账',p)

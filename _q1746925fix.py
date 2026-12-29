# -*- coding: utf-8 -*-
import sys, json
sys.path.insert(0,r'E:\jin\netclass')
import db
with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    c.execute('insert into _q6_bak select * from questions where id=?',[1746925])
    stem=u'（怀安县期末）已知m、n为常数，代数式2x⁴y+mx^(|5﹣n|)y+xy化简之后为单项式，则mⁿ的值共有（）'
    anl=(u'根据题意可得m＝﹣1，|5﹣n|＝1，求出m、n的值，然后求出mⁿ的值．\n'
         u'由题意得当m＝﹣1，|5﹣n|＝1，\n'
         u'解得：m＝﹣1，n＝4或n＝6，\n'
         u'则mⁿ＝（﹣1）⁴＝1或mⁿ＝（﹣1）⁶＝1．\n'
         u'当m＝﹣2，|5﹣n|＝4，\n'
         u'解得：m＝﹣2，n＝1或n＝9，\n'
         u'则mⁿ＝（﹣2）¹＝﹣2或mⁿ＝（﹣2）⁹＝﹣512．\n'
         u'故有三个值．\n'
         u'故选：C．')
    c.execute('update questions set stem=?,analysis=? where id=?',[stem,anl,1746925])
    c.commit()
    r=c.execute('select stem,analysis from questions where id=?',[1746925]).fetchone()
    print(r[0]); print('---'); print(r[1])
    print('=== 同类扫描 A：上标里只有 n ===')
    n1=c.execute("select count(*) from questions where pickable=1 and stem like '%|%ⁿ%|%'").fetchone()[0]
    print('题干 |…ⁿ…|', n1)
    n2=c.execute("select count(*) from questions where pickable=1 and stem like '%⁽%ⁿ%⁾%'").fetchone()[0]
    print('题干 ⁽…ⁿ…⁾', n2)
    print('=== 分析里 (数字) 后紧跟阿拉伯数字（丢上标）===')
    n3=c.execute("select count(*) from questions where pickable=1 and analysis like '%（﹣1）_%'").fetchone()[0]

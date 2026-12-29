# -*- coding: utf-8 -*-
import sys
sys.path.insert(0,r'E:\jin\netclass')
import db
stem=(u'如图【IMG:p16588_x6_2_390.png】，已知双曲线 y＝k/x 与直线 y＝mx+5 都经过点 A（1，4）．\n'
 u'（1）求双曲线和直线的表达式；\n'
 u'（2）将直线 y＝mx+5 沿 y 轴向下平移 n 个单位长度，使平移后的图象与双曲线 y＝k/x 有且只有一个交点，求 n 的值．')
anl=(u'（1）把 A（1，4）代入 y＝k/x 得 k＝4，\n'
 u'把 A（1，4）代入 y＝mx+5 得 m＝﹣1，\n'
 u'∴双曲线的表达式是 y＝4/x，直线的表达式是 y＝﹣x+5；\n'
 u'（2）设平移后直线的表达式为 y＝﹣x+5﹣n，\n'
 u'与 y＝4/x 联立得 x²﹣(5﹣n)x+4＝0，\n'
 u'当有且只有一个交点时，Δ＝0，\n'
 u'即 Δ＝(5﹣n)²﹣16＝0，\n'
 u'解得 n＝1 或 9．')
with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    if not c.execute("select count(*) from sqlite_master where type='table' and name='_stemlost_bak'").fetchone()[0]:
        c.execute('create table _stemlost_bak as select * from questions where 0')
    c.execute('insert into _stemlost_bak select * from questions where id=1252414')
    c.execute('update questions set stem=?,analysis=?,txt_bad=0 where id=1252414',[stem,anl])
    c.commit()
    r=c.execute('select stem,answer,analysis,images from questions where id=1252414').fetchone()
    print('stem:',r[0])
    print('ans:',r[1])
    print('anl:',(r[2] or '')[:120])
    print('img:',r[3])
    print()
    print('=== 其余 PDF 卷空题干（20条）逐条 ===')
    n=0
    for qid,rid,seq,st,an,nm in c.execute("""select q.id,q.resource_id,q.seq,q.stem,q.answer,r.name from questions q join resources r on r.id=q.resource_id
        where q.pickable=1 and r.ext='.pdf' and trim(replace(q.stem,'【IMG:'||substr(q.stem,instr(q.stem,'【IMG:')+6,instr(q.stem,'】')-instr(q.stem,'【IMG:')-6)||'】',''))=''
        """):
        print(' q%d rid%d s%d %s | %s'%(qid,rid,seq,(nm or '')[:38],(st or '')[:60]))
        n+=1
        if n>=25: break

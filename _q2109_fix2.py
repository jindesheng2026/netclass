# -*- coding: utf-8 -*-
import sys
sys.path.insert(0, r"E:\jin\netclass")
import db
NEW = (
u"【初步感知】\n"
u"（1）如图 1，已知△ABC 为等边三角形，点 D 为边 BC 上一动点（点 D 不与点 B，点 C 重合）．以 AD 为边向右侧作等边△ADE，连接 CE．\n"
u"求证：△ABD≌△ACE；\n"
u"【IMG:p742728_p6_q1.png】\n"
u"【类比探究】\n"
u"（2）如图 2，若点 D 在边 BC 的延长线上，随着动点 D 的运动位置不同，猜想并证明：①AB 与 CE 的位置关系为：______；②线段 EC、AC、CD 之间的数量关系为：______；\n"
u"【IMG:p742728_p6_q2.png】\n"
u"【拓展应用】\n"
u"（3）如图 3，在等边△ABC 中，AB＝3，点 P 是边 AC 上一定点且 AP＝1，若点 D 为射线 BC 上动点，以 DP 为边向右侧作等边△DPE，连接 CE、BE．请问：PE+BE 是否有最小值？若有，请直接写出其最小值；若没有，请说明理由．\n"
u"【IMG:p742728_p6_q3.png】"
)
with db.db() as c:
    c.execute("PRAGMA busy_timeout=900000")
    c.execute("insert into _q2109_bak select * from questions where id=2109740 and id not in (select id from _q2109_bak)")
    c.execute("update questions set stem=?, images=? where id=2109740",
              (NEW, '["p742728_p6_q1.png","p742728_p6_q2.png","p742728_p6_q3.png"]'))
    c.commit()
    t = tuple(c.execute("select length(stem),images from questions where id=2109740").fetchone())
    print("stem", t[0], "字 | images", t[1])

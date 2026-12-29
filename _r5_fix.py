# -*- coding: utf-8 -*-
"""#1863054 图表题：analysis 张冠李戴（是另一道「小朋友分糖」题），按原卷 p25-26 重写"""
import sys
sys.path.insert(0, r"E:\jin\netclass")
import db

APPLY = "--apply" in sys.argv

STEM = ("为了丰富学生的课余生活，拓展学生的视野，学校小卖部准备购进甲、乙两类中学生书刊．若"
        "购买 400 本甲类书刊和 300 本乙类书刊共需要 6400 元，其中甲、乙两类书刊的进价和售价如表：\n"
        "甲\t乙\n"
        "进价（元/本）\t m \t m−2\n"
        "售价（元/本）\t 20 \t 13\n"
        "（1）求甲、乙两类书刊的进价各是多少元？\n"
        "（2）第一次小卖部购进的甲、乙两类书刊共 800 本，全部售完后总利润为 5750 元，求小卖部甲、"
        "乙两类书刊分别购进多少本？")

ANA = ("本题考查了一元一次方程的应用，理解题意，准确找到等量关系列出一元一次方程是解题的关键．\n"
       "（1）根据“购买 400 本甲类书刊和 300 本乙类书刊共需要 6400 元”，列出方程即可；\n"
       "（2）设甲类书刊购进 x 本，则乙类书刊购进 800−x 本，结合“购进的甲、乙两类书刊共 800 本，"
       "全部售完后总利润为 5750 元”，列出方程求解 x 的值即可。\n"
       "【详解】（1）解：由题意得，400m+300(m−2)=6400，解得 m=10，m−2=10−2=8，\n"
       "答：甲类书刊的进价是 10 元，乙类书刊的进价是 8 元。\n"
       "（2）设甲类书刊购进 x 本，则乙类书刊购进 800−x 本，\n"
       "由题意得，(20−10)x+(13−8)(800−x)=5750，解得 x=350，800−x=800−350=450，\n"
       "答：甲类书刊购进 350 本，则乙类书刊购进 450 本。")

old = db.q1("select stem,answer,analysis from questions where id=?", (1863054,))
print("修前 stem:", (old["stem"] or "").replace("\n", " ⏎ ")[:260])
print("修前 ana :", (old["analysis"] or "").replace("\n", " ⏎ ")[:200])
print("\n修后 ana :", ANA.replace("\n", " ⏎ ")[:260])

if APPLY:
    with db.db() as conn:
        conn.execute("PRAGMA busy_timeout=900000")
        conn.execute("drop table if exists _q1863054_bak")
        conn.execute("create table _q1863054_bak as select id,stem,answer,analysis from questions where id=1863054")
        conn.execute("UPDATE questions SET stem=?,analysis=? WHERE id=?", (STEM, ANA, 1863054))
        conn.commit()
        r = conn.execute("select stem,analysis from questions where id=1863054").fetchone()
        print("\n已写库，备份 _q1863054_bak")
        print("  小朋友残留:", "小朋友" in (r[1] or ""), " 4(x-1)残留:", "4(x-1)" in (r[1] or ""))
else:
    print("\ndry（加 --apply 执行）")

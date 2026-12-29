# -*- coding: utf-8 -*-
import sys; sys.path.insert(0,r"E:\jin\netclass")
import db, app
STEM = ("为了丰富学生的课余生活，拓展学生的视野，学校小卖部准备购进甲、乙两类中学生书刊．若"
        "购买 400 本甲类书刊和 300 本乙类书刊共需要 6400 元，其中甲、乙两类书刊的进价和售价如表：\n"
        "|  | 甲 | 乙 |\n"
        "| 进价（元/本） | m | m−2 |\n"
        "| 售价（元/本） | 20 | 13 |\n"
        "（1）求甲、乙两类书刊的进价各是多少元？\n"
        "（2）第一次小卖部购进的甲、乙两类书刊共 800 本，全部售完后总利润为 5750 元，求小卖部甲、乙两类书刊分别购进多少本？")
with db.db() as conn:
    conn.execute("PRAGMA busy_timeout=900000")
    conn.execute("UPDATE questions SET stem=? WHERE id=?", (STEM, 1863054)); conn.commit()
print("stem 已改为竖线表格")
with app.app.test_request_context("/"):
    h = app.render_q(STEM, 732267, opt=False)
print("table 标签:", h.count("<table"), " tr:", h.count("<tr"))
i=h.find("<table"); print(h[i:i+220])

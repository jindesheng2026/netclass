import sys; sys.path.insert(0,r"E:\jin\netclass")
import db
STEM="""某商店销售一种商品，在“双十一”期间开展了线上、线下两种促销活动，某一天的线上销售情况统计如下：

| | 单件利润/元 | 销量/件 |
| --- | --- | --- |
| 第1单 | a | 2 |
| 第2单 | b | 4 |
| 第3单 | c | 4 |

（1）这一天线下的销售总利润比线上销售总利润少 (a+3b+5c) 元，这天线下的销售总利润多少元？
（2）若线下销售的总件数比线上的总件数少 5 件，求线上销售每件商品的平均利润比线下每件商品的平均利润多多少元？"""
ANS="（1）这天线下的销售总利润为 (a+b-c) 元；（2）这天线上销售每件商品的平均利润比线下每件商品的平均利润多 (1/5 b + 3/5 c) 元"
ANL="本题考查列代数式、整式加减的应用．\n（1）根据“线下的销售总利润 = 线上销售总利润 - (a+3b+5c)”列式并化简即可；\n（2）分别表示出线上销售每件商品的平均利润和线下每件商品的平均利润，然后相减即可；正确理解题意是解题的关键．\n（1）解：依题意，得：\n(2a+4b+4c)-(a+3b+5c) = 2a+4b+4c-a-3b-5c = a+b-c，\n∴ 这天线下的销售总利润为 (a+b-c) 元；\n（2）依题意，得：\n(2a+4b+4c)/10 - (a+b-c)/5\n= (1/5 a + 2/5 b + 2/5 c) - (1/5 a + 1/5 b - 1/5 c)\n= 1/5 b + 3/5 c，\n∴ 线上销售每件商品的平均利润比线下每件商品的平均利润多 (1/5 b + 3/5 c) 元．"
with db.db() as conn:
    conn.execute("PRAGMA busy_timeout=900000")
    conn.execute("drop table if exists _q2100421_bak")
    conn.execute("create table _q2100421_bak as select * from questions where id=2100421")
    conn.execute("update questions set stem=?,answer=?,analysis=?,images='[]' where id=2100421",(STEM,ANS,ANL))
    conn.commit()
    r=db.q1("select stem,answer,analysis,images from questions where id=2100421")
print("stem:",r["stem"][:200].replace("\n"," / "))
print("ans:",r["answer"])
print("img:",r["images"])

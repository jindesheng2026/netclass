import sys, re, json; sys.path.insert(0,r"E:\jin\netclass")
import db
STEM="""某商店销售一种商品，在“双十一”期间开展了线上、线下两种促销活动，某一天的线上销售情况统计如下：

| | 单件利润/元 | 销量/件 |
| 第1单 | a | 2 |
| 第2单 | b | 4 |
| 第3单 | c | 4 |

（1）这一天线下的销售总利润比线上销售总利润少 (a+3b+5c) 元，这天线下的销售总利润多少元？
（2）若线下销售的总件数比线上的总件数少 5 件，求线上销售每件商品的平均利润比线下每件商品的平均利润多多少元？"""
with db.db() as conn:
    conn.execute("PRAGMA busy_timeout=900000")
    conn.execute("update questions set stem=? where id=2100421",(STEM,))
    conn.commit()
    r=db.q1("select stem from questions where id=2100421")
import app
with app.app.test_request_context('/'):
    h=app.render_q(r["stem"],739072,opt=False)
print("table:",h.count("<table"),"tr:",h.count("<tr"),"含---:",("---" in h))
print(h[h.find("<table"):h.find("<table")+260])
# 全库扫描 markdown 分隔行
pat=re.compile(r"\|\s*-{3,}\s*\|")
rows=db.qall("select id,stem from questions where stem like '%|%' and stem like '%---%'")
bad=[x["id"] for x in rows if pat.search(x["stem"] or "")]
print("stem 含 markdown 分隔行:",len(bad),"（总含 --- 的",len(rows),"）")
json.dump(bad,open(r"E:\jin\netclass\data\export\表格分隔行_20261214.json","w"),ensure_ascii=False)

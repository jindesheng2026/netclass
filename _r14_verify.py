import sys; sys.path.insert(0,r"E:\jin\netclass")
import db, app
with app.app.test_request_context('/'):
    h=app.render_q(db.q1("select stem from questions where id=2100421")["stem"], 739072, opt=False)
print("<table 个数:",h.count("<table")," <tr 个数:",h.count("<tr"))
print(h[h.find("<table"):h.find("<table")+300] if "<table" in h else "无表格")
print("---- answer ----")
with app.app.test_request_context('/'):
    a=app.render_q(db.q1("select answer from questions where id=2100421")["answer"], 739072, opt=False)
print(a[:300])

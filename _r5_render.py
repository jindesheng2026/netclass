import sys, re; sys.path.insert(0,r"E:\jin\netclass")
import db, app
with app.app.test_request_context("/"):
    html = app.render_q(db.q1("select stem from questions where id=?",(1863054,))["stem"], 732267, opt=False)
print(html[:1400])
print("...表格标签数:", html.count("<table"), " 行数:", html.count("<tr"))

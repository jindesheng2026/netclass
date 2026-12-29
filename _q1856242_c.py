import sys; sys.path.insert(0,r"E:\jin\netclass")
import db, app
print("x^(4) 用法", db.q1("select count(*) n from questions where pickable=1 and stem like '%x^(4)%'")["n"])
print("unicode x⁴", db.q1("select count(*) n from questions where pickable=1 and stem like '%x⁴%'")["n"])
print("unicode x²", db.q1("select count(*) n from questions where pickable=1 and stem like '%x²%'")["n"])
with app.app.test_request_context('/'):
    for t in ["4x^(4)","4x⁴","(1−2x²)²","4x4"]:
        print(repr(t),"→",app.render_q(t,731965,opt=False)[:120].replace("\n"," "))

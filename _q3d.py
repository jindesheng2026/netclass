import sys, re; sys.path.insert(0,r"E:\jin\netclass")
import db
for r in db.qall("select id,seq,analysis from questions where resource_id=731663 and analysis like ? order by seq",("%\ufffd%",)):
    a=r["analysis"]
    for m in re.finditer(r".{0,18}\ufffd.{0,26}",a):
        print(r["id"],r["seq"],"|",repr(m.group(0)))
    print()

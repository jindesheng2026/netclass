import sqlite3,json,os
from PIL import Image
c=sqlite3.connect(r"E:\jin\netclass\data\app.db")
c.row_factory=sqlite3.Row
r=dict(c.execute("select * from questions where id=1650672").fetchone())
for k in ('id','resource_id','seq','qtype','pickable','has_answer','opts_bad'):
    print(k,'=',r.get(k))
print('--- stem ---'); print(r['stem'])
print('--- options ---'); print(r['options'])
print('--- answer ---'); print(r['answer'])
print('--- analysis ---'); print((r['analysis'] or '')[:400])
print('--- images ---'); print(r['images'])
rs=dict(c.execute("select id,name,subject,grade,text_len,question_count from resources where id=?",(r['resource_id'],)).fetchone())
print(rs)
import re
for fn in re.findall(r"【IMG:([^】]+)】", (r['stem'] or '')+(r['options'] or '')+(r['analysis'] or '')):
    p=os.path.join(r"E:\jin\netclass\data\media",str(r['resource_id']),fn)
    if os.path.exists(p):
        im=Image.open(p); print("  %s %dx%d %dB"%(fn,im.width,im.height,os.path.getsize(p)))
    else: print("  %s 不存在"%fn)

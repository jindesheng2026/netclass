# -*- coding: utf-8 -*-
import os,sys,sqlite3,re
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
def contact(s):
    return bool(re.search(r'加.{0,6}微信|扫码|咨询电话|联系电话|报名热线|咨询热线|老师微信|微信二维码|公众号关注|电话报名|VX[:：]|vx[:：]',s) and len(s)<45)
db=sqlite3.connect(r'file:%s?mode=ro'%config.DB_PATH,uri=True); db.row_factory=sqlite3.Row
rows=db.execute("SELECT id,stem FROM questions WHERE pickable=1").fetchall()
out=[]
for r in rows:
    for ln in (r['stem'] or '').split('\n'):
        s=ln.strip()
        if contact(s): out.append((r['id'],s))
print('contact行',len(out),'题',len(set(x[0] for x in out)))
for x in out: print(x)
db.close()

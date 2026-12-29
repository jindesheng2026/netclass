# -*- coding: utf-8 -*-
import sqlite3, os, collections
ROOT=r"E:\jin\netclass"
con=sqlite3.connect(r"file:"+os.path.join(ROOT,"data","app.db")+"?mode=ro",uri=True)
con.row_factory=sqlite3.Row
rows=con.execute("""SELECT q.stem,q.analysis,f.detail FROM quality_flags f JOIN questions q ON q.id=f.qid
  WHERE f.flag='watermark_banner' AND f.active=1 AND q.pickable=1""").fetchall()
c=collections.Counter((r["detail"] or "")[:30] for r in rows)
for k,v in c.most_common(10): print(" ",v,k)
# 题干含水印词？
import re
WM=re.compile(r"水印|彩条|扫码|二维码|微信|公众号|更多资料|电子版|下载|QQ群|咨询电话|联系人")
wm=[r for r in rows if WM.search(r["stem"] or "")]
print("题干含水印词",len(wm))
con.close()

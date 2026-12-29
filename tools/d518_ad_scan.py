# -*- coding: utf-8 -*-
import sqlite3, os, re
ROOT = r"E:\jin\netclass"
con = sqlite3.connect(r"file:"+os.path.join(ROOT,"data","app.db")+"?mode=ro", uri=True)
con.row_factory = sqlite3.Row
STRONG = re.compile(r"https?://|www\.|加微信|微信号|QQ\s*群号|扫码(关注|加群|领取资料|下载资料)|公众号关注|联系电话\s*[:：]")
rows = con.execute("SELECT id,resource_id,qtype,stem,options,answer FROM questions WHERE pickable=1").fetchall()
hit=[]
for r in rows:
    blob=" ".join([r["stem"] or "",r["options"] or "",r["answer"] or ""])
    m=STRONG.search(blob)
    if m: hit.append((r["id"],r["resource_id"],r["qtype"],m.group(0),blob[:90].replace("\n"," ")))
print("强广告/外链:", len(hit))
for x in hit[:30]:
    print("  #%d rid=%s [%s] 命中:%s | %s" % x)
con.close()

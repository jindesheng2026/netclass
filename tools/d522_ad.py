# -*- coding: utf-8 -*-
import sqlite3, os, re, sys
ROOT=r"E:\jin\netclass"; sys.path.insert(0,ROOT)
con=sqlite3.connect(r"file:"+os.path.join(ROOT,"data","app.db")+"?mode=ro",uri=True)
con.row_factory=sqlite3.Row
AD=re.compile(u"微信公众号|关注公众号|扫码关注|二维码下载|下载APP|下载 app|网课|辅导班|培训机构|咨询电话|联系电话|客服微信|微信号|加微信|淘宝|天猫|京东|拼多多|购买链接|报名入口|扫码领取|名师辅导|提分|咨询热线|www\.|http|链接:|网址")
rows=con.execute("SELECT id,resource_id,qtype,stem,answer,analysis FROM questions WHERE pickable=1").fetchall()
hit=[]
for r in rows:
    blob="\n".join([r["stem"] or "",r["answer"] or "",r["analysis"] or ""])
    m=AD.search(blob)
    if m: hit.append((r,m.group(0)))
print("广告/联系方式命中",len(hit))
for r,w in hit[:25]:
    print("  #%d [%s] %s"%(r["id"],r["qtype"],w))
con.close()

# -*- coding: utf-8 -*-
import sqlite3, os, re
ROOT = r"E:\jin\netclass"
con = sqlite3.connect(r"file:"+os.path.join(ROOT,"data","app.db")+"?mode=ro", uri=True)
con.row_factory = sqlite3.Row
IMG = re.compile(r"【IMG:([^】]+)】")
rows = con.execute("SELECT id,resource_id,qtype,stem,options,answer,analysis FROM questions WHERE pickable=1").fetchall()

# 族1: 解析挂图片（analysis 含 IMG）
anl_img = []
# 族2: 题干/选项/答案含广告推广链接
AD = re.compile(r"https?://|www\.|加微信|微信号|QQ\s*群|扫码(关注|领取|下载|加群)|公众号|关注我|转发|淘宝|拼多多|抖音号|联系电话|1[3-9]\d{9}")
ad = []
# 族3: 题干提到表格/图但无任何 IMG（主体图/表丢失线索）
NOFIG = re.compile(r"下表|如图|如下图|右图|上图|如图所示|图\s*\d|装置图|电路图|数轴|坐标系|示意图")
nofig = []

for r in rows:
    a = r["analysis"] or ""
    if IMG.search(a):
        anl_img.append((r["id"], r["resource_id"], r["qtype"], len(IMG.findall(a)),
                        (r["stem"] or "")[:40], a[:80].replace("\n"," ")))
    blob = " ".join([r["stem"] or "", r["options"] or "", r["answer"] or ""])
    m = AD.search(blob)
    if m:
        ad.append((r["id"], r["resource_id"], r["qtype"], m.group(0), blob[:80].replace("\n"," ")))
    if NOFIG.search(r["stem"] or "") and not IMG.search(r["stem"] or ""):
        nofig.append((r["id"], r["resource_id"], r["qtype"], (r["stem"] or "")[:60]))

print("解析挂IMG:", len(anl_img))
for x in anl_img[:15]:
    print("  #%d rid=%s [%s] 图%d 干:%s | 析:%s" % x)
print("\n广告/链接:", len(ad))
for x in ad[:15]:
    print("  #%d rid=%s [%s] 命中:%s | %s" % x)
print("\n提图但无图:", len(nofig))
for x in nofig[:10]:
    print("  #%d rid=%s [%s] %s" % x)
con.close()

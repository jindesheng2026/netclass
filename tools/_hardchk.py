# -*- coding: utf-8 -*-
import os, glob, sqlite3, json, csv
c = sqlite3.connect(r"E:\jin\netclass\data\app.db")
rids = ["17227","17648","13251","13144","13219","13233","19589","13336","51553","51550","734111","736265","734111"]
for rid in dict.fromkeys(rids):
    d = r"E:\jin\netclass\data\media\%s" % rid
    n = len(os.listdir(d)) if os.path.isdir(d) else -1
    row = c.execute("select name, subject, ext, size, path from resources where id=?", (rid,)).fetchone()
    # 该卷题数 / 图片引用数
    cnt = c.execute("select count(*), sum(case when images is not null and images!='[]' then 1 else 0 end) from questions where resource_id=?", (rid,)).fetchone()
    print(rid, "media文件数=%s" % n, "题数=%s 带图=%s" % cnt, "|", (row[0] or "")[:40] if row else "无记录", row[1] if row else "", row[2] if row else "")
# 卷17227 的题里引用了哪些图
print("--- 17227 引用图抽样 ---")
for (im,) in c.execute("select images from questions where resource_id='17227' and images is not null and images!='[]' limit 8"):
    print(im[:200])

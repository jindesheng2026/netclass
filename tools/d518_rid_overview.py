# -*- coding: utf-8 -*-
import sqlite3, os, sys, collections
ROOT = r"E:\jin\netclass"
MEDIA = os.path.join(ROOT, "data", "media")
con = sqlite3.connect(r"file:" + os.path.join(ROOT, "data", "app.db") + "?mode=ro", uri=True)
con.row_factory = sqlite3.Row

for rid in [int(x) for x in sys.argv[1:]]:
    rows = con.execute("""SELECT id,seq,qtype,stem,answer,analysis,options,pickable
                           FROM questions WHERE resource_id=? ORDER BY seq,id""", (rid,)).fetchall()
    print("=" * 90)
    print("rid=%s 题数=%d" % (rid, len(rows)))
    # 卷目录
    d = os.path.join(MEDIA, str(rid))
    if os.path.isdir(d):
        files = os.listdir(d)
        print("  media 文件 %d 个；样例: %s" % (len(files), files[:5]))
    else:
        print("  media 目录缺失")
    for r in rows:
        stem = (r["stem"] or "").replace("\n", " ")
        ans = (r["answer"] or "").replace("\n", " ")
        ana = (r["analysis"] or "")
        ana_len = len(ana)
        # 解析尾部截断提示：解析最后一行碎片/无句号收尾
        tail = ana.strip().split("\n")[-1][:30] if ana.strip() else ""
        print("  #%d seq=%s %s pick=%s stem=%d 答=%d 解析=%d | 尾:%s" % (
            r["id"], r["seq"], r["qtype"], r["pickable"], len(stem), len(ans), ana_len, tail))
con.close()

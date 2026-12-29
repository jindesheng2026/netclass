# -*- coding: utf-8 -*-
"""全库扫 options / answer / analysis 里的【IMG:】引用是否缺失或 0 字节"""
import os, re, sqlite3, collections

APP = r"E:\jin\netclass"
MEDIA = os.path.join(APP, "data", "media")
IMG = re.compile(r'【IMG:([^】]+)】')

con = sqlite3.connect(os.path.join(APP, "data", "app.db"))
cur = con.execute("select id, resource_id, options, answer, analysis from questions")
miss = zero = 0
bad_q = []
n_ref = 0
for qid, rid, opts, ans, ana in cur:
    for field, txt in (('options', opts), ('answer', ans), ('analysis', ana)):
        for fn in IMG.findall(txt or ''):
            n_ref += 1
            fp = os.path.join(MEDIA, str(rid), os.path.basename(fn))
            if not os.path.exists(fp):
                miss += 1
                bad_q.append((qid, rid, field, fn, '缺失'))
            elif os.path.getsize(fp) == 0:
                zero += 1
                bad_q.append((qid, rid, field, fn, '0字节'))
print("options/answer/analysis 图引用 %d 条" % n_ref)
print("缺失 %d / 0字节 %d / 涉及题 %d" % (miss, zero, len({b[0] for b in bad_q})))
byvol = collections.Counter((b[1], b[4]) for b in bad_q)
for (rid, k), c in byvol.most_common(15):
    print("   卷 %-8s %-4s %d" % (rid, k, c))
print("\n明细前 40 条:")
for b in bad_q[:40]:
    print("   #%s 卷%s %s %s %s" % b)
con.close()

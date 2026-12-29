# -*- coding: utf-8 -*-
"""四科配对补答案（strict：只抄题干确实相似的题），写明细 CSV"""
import sqlite3, sys, os, csv
sys.stdout.reconfigure(encoding="utf-8")
sys.path.insert(0, r"E:\jin\netclass")
os.chdir(r"E:\jin\netclass")
import db, answer_fill

LOG = r"data\export\配对补答案_明细.csv"
rows = db.qall("""SELECT id,name,subject,question_count FROM resources
   WHERE parse_status IN ('parsed','noanswer') AND COALESCE(answer_count,0)=0
     AND COALESCE(question_count,0)>0 AND dup_of IS NULL
     AND subject IN ('英语','语文','生物','地理')
   ORDER BY subject, id""")
new = not os.path.exists(LOG)
f = open(LOG, "a", encoding="utf-8-sig" if new else "utf-8", newline="")
w = csv.writer(f)
if new:
    w.writerow(["rid", "subject", "src_rid", "wrote", "left", "name", "src_name"])
tot = 0
n = 0
for r in rows:
    p = answer_fill.strict_find_pair(r['id'])
    if not p:
        continue
    wrote, left = answer_fill.copy_pair_answers(r['id'], p['id'], strict=True)
    if wrote:
        answer_fill.refresh(r['id'])
        tot += wrote
        n += 1
        print("卷%d %s 抄 %d（源%d）" % (r['id'], r['subject'], wrote, p['id']), flush=True)
    w.writerow([r['id'], r['subject'], p['id'], wrote, left, r['name'][:40], p['name'][:36]])
f.close()
print("完成：%d 卷抄到答案，共 %d 条" % (n, tot))

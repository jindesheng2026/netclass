# -*- coding: utf-8 -*-
"""抽样影子重解析：ans=0 的卷，重跑解析能补回多少答案（不写库）
用法：python tools\_ans_gap_shadow2.py [样本数]
"""
import sqlite3, sys, os, time, random
sys.stdout.reconfigure(encoding="utf-8")
sys.path.insert(0, r"E:\jin\netclass")
os.chdir(r"E:\jin\netclass")
import parser as P

N = int(sys.argv[1]) if len(sys.argv) > 1 else 100
c = sqlite3.connect(r"data\app.db")
c.row_factory = sqlite3.Row
rows = c.execute("""SELECT * FROM resources WHERE parse_status IN ('parsed','noanswer')
   AND COALESCE(answer_count,0)=0 AND ext IN ('.doc','.docx','.pdf')
   ORDER BY random() LIMIT ?""", (N,)).fetchall()

stat = {'gain_doc': 0, 'gain_q': 0, 'gain_ans': 0, 'same': 0, 'err': 0, 'genuine': 0}
detail = []
t0 = time.time()
for r in rows:
    r = dict(r)
    try:
        status, qs, msg, quality = P.parse_resource(r)
    except Exception as e:
        stat['err'] += 1
        continue
    ans = sum(1 for q in qs if q.get('has_answer'))
    if ans > 0:
        stat['gain_doc'] += 1
        stat['gain_q'] += len(qs)
        stat['gain_ans'] += ans
        detail.append((r['id'], r['subject'], len(qs), ans, r['name'][:34]))
    else:
        stat['same'] += 1
print("样本 %d 卷，%.0fs" % (len(rows), time.time() - t0))
print("能补出答案的卷 %d（补回答案 %d 个，涉及题 %d 道）；仍无答案 %d；出错 %d"
      % (stat['gain_doc'], stat['gain_ans'], stat['gain_q'], stat['same'], stat['err']))
print("--- 能补的明细（前 20）---")
for d in detail[:20]:
    print("  #%-8s %-4s 题%3d 答案%3d  %s" % d)

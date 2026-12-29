# -*- coding: utf-8 -*-
"""同一批卷：库里现存的答案数 vs 用新代码重解析出来的答案数，确认「不剥图」没有让答案变少。"""
import os
import sys

sys.stdout.reconfigure(encoding="utf-8")
ROOT = r"E:\jin\netclass"
sys.path.insert(0, ROOT)
os.chdir(ROOT)
import db
import parser

N = int(sys.argv[1]) if len(sys.argv) > 1 else 60
rows = db.qall("""SELECT id,name,path,subject,answer_count,question_count FROM resources
                  WHERE path IS NOT NULL AND path<>'' AND parse_status='parsed'
                  ORDER BY RANDOM() LIMIT ?""", (N,))

old_ans = new_ans = old_q = new_q = 0
worse = []
for r in rows:
    try:
        qs = parser.parse_resource(dict(r))[1]
    except Exception:
        continue
    na = sum(1 for q in qs if (q.get('answer') or '').strip())
    oq, oa = r['question_count'] or 0, r['answer_count'] or 0
    old_q += oq
    old_ans += oa
    new_q += len(qs)
    new_ans += na
    if oa - na >= 3:
        worse.append((r['id'], oq, oa, len(qs), na))

print("抽样 %d 卷" % len(rows))
print("库里：%d 题 / %d 答案" % (old_q, old_ans))
print("重解析：%d 题 / %d 答案" % (new_q, new_ans))
print("答案减少 >=3 的卷：%d 卷" % len(worse))
for w in worse[:8]:
    print("   卷%s 库 %d题/%d答案 -> 新 %d题/%d答案" % w)

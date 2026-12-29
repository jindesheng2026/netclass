# -*- coding: utf-8 -*-
"""D203 回归：答案不再剥图后，重新解析一批卷看三项是否正常
①有答案题数有没有掉（剥图回退是否引发 _ans_sane 拒收）；②答案含图占比；③答案长度是否失控。"""
import os
import sys

sys.stdout.reconfigure(encoding="utf-8")
ROOT = r"E:\jin\netclass"
sys.path.insert(0, ROOT)
os.chdir(ROOT)
import db
import parser

N = int(sys.argv[1]) if len(sys.argv) > 1 else 120
SUBJ = sys.argv[2] if len(sys.argv) > 2 else ''

rows = db.qall("""SELECT id,name,path,subject,answer_count,question_count FROM resources
                  WHERE path IS NOT NULL AND path<>'' AND parse_status='parsed'
                    AND (?='' OR subject=?) ORDER BY RANDOM() LIMIT ?""", (SUBJ, SUBJ, N))

tot = withans = withimg = longans = fail = 0
samples = []
for r in rows:
    try:
        res = parser.parse_resource(dict(r))
        qs = res[1]
    except Exception:
        fail += 1
        continue
    for q in qs:
        tot += 1
        a = q.get('answer') or ''
        if a.strip():
            withans += 1
            if '【IMG:' in a:
                withimg += 1
                if len(samples) < 5:
                    samples.append((r['id'], q.get('_num'), a[:90]))
            if len(a) > 300:
                longans += 1

print("抽样 %d 卷（解析失败 %d）" % (len(rows), fail))
print("题目合计 %d，有答案 %d（%.1f%%），其中答案含图 %d（占答案 %.2f%%），答案 >300 字 %d"
      % (tot, withans, withans * 100.0 / max(tot, 1), withimg,
         withimg * 100.0 / max(withans, 1), longans))
print()
for rid, num, a in samples:
    print("  卷%s #%s 答案：%s" % (rid, num, a.replace('\n', ' ')))

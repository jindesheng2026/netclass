# -*- coding: utf-8 -*-
"""全库答案形态体检（只读）：
   把每条已有答案过一遍 parser._ans_sane（合并后的答案门），统计拒绝率、
   原因分布、学科/题型/分卷分布，输出明细 CSV 供人工复核。
   不写库、不改库。
"""
import sys, os, csv, time, sqlite3, collections
sys.path.insert(0, r'E:\jin\netclass')
sys.stdout.reconfigure(encoding='utf-8')
import parser as P

DB = r'E:\jin\netclass\data\app.db'
OUT_DIR = r'E:\jin\netclass\data\export'
ts = time.strftime('%Y%m%d_%H%M%S')
detail = os.path.join(OUT_DIR, '全库答案形态体检_%s.csv' % ts)

con = sqlite3.connect(DB)
con.row_factory = sqlite3.Row
print('[1/4] 载入卷元数据…')
meta = {}
for r in con.execute('SELECT id,name,subject,grade,stage FROM resources'):
    meta[r['id']] = (r['name'] or '', r['subject'] or '', r['grade'] or '')

print('[2/4] 扫描题目…')
n_all = n_ans = n_rej = 0
by_reason = collections.Counter()
by_subj = collections.Counter()
by_subj_ans = collections.Counter()
by_type = collections.Counter()
by_type_ans = collections.Counter()
by_rid = collections.Counter()
by_rid_ans = collections.Counter()
samples = collections.defaultdict(list)

f = open(detail, 'w', encoding='utf-8-sig', newline='')
w = csv.writer(f)
w.writerow(['qid', 'rid', '学科', '年级', '卷名', 'qtype', 'seq', '答案', '拒收原因'])

cur = con.execute(
    "SELECT id,resource_id,seq,qtype,stem,answer FROM questions "
    "WHERE answer IS NOT NULL AND length(answer)>0")
while True:
    rows = cur.fetchmany(20000)
    if not rows:
        break
    for r in rows:
        n_all += 1
        rid = r['resource_id']
        nm, subj, grade = meta.get(rid, ('', '', ''))
        q = {'stem': r['stem'], 'qtype': r['qtype']}
        ok, why = P._ans_sane(q, r['answer'], why=True)
        n_ans += 1
        by_subj_ans[subj] += 1
        by_type_ans[r['qtype']] += 1
        by_rid_ans[rid] += 1
        if not ok:
            n_rej += 1
            by_reason[why] += 1
            by_subj[subj] += 1
            by_type[r['qtype']] += 1
            by_rid[rid] += 1
            if len(samples[why]) < 6:
                samples[why].append((r['id'], subj, r['qtype'], (r['answer'] or '')[:60]))
            w.writerow([r['id'], rid, subj, grade, nm[:40], r['qtype'], r['seq'],
                        (r['answer'] or '')[:120].replace('\n', ' '), why])
    if n_all % 200000 == 0:
        print('  …已扫 %d 条，拒收 %d' % (n_all, n_rej))
f.close()

print('\n[3/4] 汇总')
print('题目总数 %d；有答案 %d；拒收 %d = %.2f%%' % (n_all, n_ans, n_rej, 100.0 * n_rej / max(1, n_ans)))
print('\n按原因：')
for k, v in by_reason.most_common():
    print('  %-16s %6d  %.2f%%' % (k, v, 100.0 * v / max(1, n_ans)))
print('\n按学科（拒收 / 有答案 / 比例）：')
for s, v in by_subj.most_common(12):
    a = by_subj_ans[s]
    print('  %-8s %6d / %7d = %.2f%%' % (s or '(空)', v, a, 100.0 * v / max(1, a)))
print('\n按题型（拒收 / 有答案 / 比例）：')
for t, v in by_type.most_common():
    a = by_type_ans[t]
    print('  %-8s %6d / %7d = %.2f%%' % (t, v, a, 100.0 * v / max(1, a)))
print('\n拒收最多的 30 卷：')
for rid, v in by_rid.most_common(30):
    nm, subj, grade = meta.get(rid, ('', '', ''))
    a = by_rid_ans[rid]
    print('  %-8s %s  %d/%d (%.0f%%)  %s' % (rid, subj, v, a, 100.0 * v / max(1, a), nm[:36]))

print('\n[4/4] 每类原因抽样：')
for k in by_reason:
    print('  [%s]' % k)
    for qid, subj, t, a in samples[k]:
        print('    %-8s %-6s %-5s %r' % (qid, subj, t, a))
print('\n明细 -> %s' % detail)

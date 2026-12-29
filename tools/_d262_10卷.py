# -*- coding: utf-8 -*-
"""D262：10 卷数学重解析 + 原卷对照（第一层）
python _d262_10卷.py --offset 2000 --n 10
"""
import sys, os, csv, sqlite3, argparse, time, json, re
sys.path.insert(0, r'E:\jin\netclass')
sys.stdout.reconfigure(encoding='utf-8')
import parser as P, origcheck as OC

ap = argparse.ArgumentParser()
ap.add_argument('--offset', type=int, default=2000)
ap.add_argument('--n', type=int, default=10)
ap.add_argument('--subject', default='数学')
a = ap.parse_args()

DB = r'E:\jin\netclass\data\app.db'
TMP = r'E:\jin\netclass\data\media\_d262tmp'
os.makedirs(TMP, exist_ok=True)
P.MEDIA_DIR = TMP   # 影子解析：图片写到临时目录，不动生产 media

con = sqlite3.connect(DB, timeout=120)
con.row_factory = sqlite3.Row
picks = con.execute("""SELECT id,name,path,subject,question_count,answer_count,parse_status
                       FROM resources
                       WHERE subject LIKE ? AND path LIKE '%.pdf'
                         AND question_count BETWEEN 20 AND 80 AND answer_count>=5
                         AND parse_status='parsed'
                       ORDER BY id LIMIT ? OFFSET ?""",
                    ('%' + a.subject + '%', a.n, a.offset)).fetchall()
print('抽到 %d 卷' % len(picks))

OUT = []
DETAIL = []
for r in picks:
    rid = r['id']
    t0 = time.time()
    try:
        res = P.parse_resource(dict(r))
        status, qs = res[0], res[1]
    except Exception as e:
        print('卷%d 解析异常 %s' % (rid, e))
        continue
    ncov = [q.get('_cov', 0.0) for q in qs]
    bad = [q for q in qs if q.get('_cov', 0.0) < OC.MINCOV]
    okn = len(qs) - len(bad)
    ratio = okn / max(1, len(qs))
    verdict = 'noblocks' if not qs else ('fail' if ratio < OC.MIN_PAPER_RATIO else ('few_bad' if bad else 'ok'))
    nans = sum(1 for q in qs if q.get('has_answer'))
    keys = {re.sub(r'\s', '', (q.get('stem') or ''))[:55] for q in qs}
    dup = len(qs) - len(keys)
    print('卷%-6d %-34s 新题%-4d 库题%-4d 重复%-4d 新答案%-4d 库答案%-4d 对上%.0f%% %s (%.1fs)'
          % (rid, (r['name'] or '')[:32], len(qs), r['question_count'], dup, nans,
             r['answer_count'], ratio * 100, verdict, time.time() - t0))
    OUT.append({'rid': rid, 'name': r['name'], 'newq': len(qs), 'bankq': r['question_count'],
                'dup': dup, 'newans': nans, 'bankans': r['answer_count'], 'ok': okn, 'bad': len(bad),
                'ratio': round(ratio, 3), 'status': status, 'verdict': verdict})
    for q in bad[:6]:
        DETAIL.append([rid, q.get('seq'), q.get('_paper_no'), '%.2f' % q.get('_cov', 0.0),
                       (q.get('stem') or '')[:60].replace('\n', ' ')])

ts = time.strftime('%Y%m%d_%H%M%S')
p1 = r'E:\jin\netclass\data\export\D262_10卷对照_%s.csv' % ts
with open(p1, 'w', encoding='utf-8-sig', newline='') as f:
    w = csv.writer(f)
    w.writerow(['rid', '卷名', '新题数', '库题数', '重复题', '新答案', '库答案', '对上', '对不上', '对上率', '判定', '解析状态'])
    for o in OUT:
        w.writerow([o['rid'], o['name'], o['newq'], o['bankq'], o['dup'], o['newans'], o['bankans'],
                    o['ok'], o['bad'], o['ratio'], o['verdict'], o['status']])
p2 = r'E:\jin\netclass\data\export\D262_失配样例_%s.csv' % ts
with open(p2, 'w', encoding='utf-8-sig', newline='') as f:
    w = csv.writer(f)
    w.writerow(['rid', 'seq', '卷面题号', '覆盖率', '题干前60字'])
    for d in DETAIL:
        w.writerow(d)

tot_q = sum(o['newq'] for o in OUT)
tot_bad = sum(o['bad'] for o in OUT)
print('\n合计：%d 卷、%d 题，对不上 %d 题（%.1f%%）' % (len(OUT), tot_q, tot_bad,
                                                  100.0 * tot_bad / max(1, tot_q)))
print('判定：ok %d / few_bad %d / fail %d' % (
    sum(1 for o in OUT if o['verdict'] == 'ok'),
    sum(1 for o in OUT if o['verdict'] == 'few_bad'),
    sum(1 for o in OUT if o['verdict'] == 'fail')))
print(p1); print(p2)

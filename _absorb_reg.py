# -*- coding: utf-8 -*-
"""接入回归：同一卷分别用 absorb=False / True 走完整抽取，比较行序与按题号切出的题干。
只读 PDF，不写库。"""
import sys, re, csv, random, sqlite3
sys.path.insert(0, r'E:\jin\netclass')
import review_kit as RK
import textkit

QNO = re.compile(u'^\\s*(\\d{1,3})\\s*[．.、]')

def split_q(lines):
    qs = []; cur = None
    for l in lines:
        t = (l or '').strip()
        if not t:
            continue
        m = QNO.match(t)
        if m:
            cur = [m.group(1), [t]]; qs.append(cur)
        elif cur:
            cur[1].append(t)
    return qs

conn = sqlite3.connect(r'E:\jin\netclass\data\app.db'); conn.execute('PRAGMA busy_timeout=300000')
allr = [r[0] for r in conn.execute(
    "select id from resources where subject='数学' and parse_status='parsed' and question_count>0")]
known = [736586, 737982, 737941]
random.seed(91)
RIDS = known + random.sample([x for x in allr if x not in known], 27)
print('回归卷数', len(RIDS))

rows = []
tot_a = tot_b = 0; diff_q = 0; same_q = 0
for rid in RIDS:
    try:
        path = RK.to_pdf(rid)
        a, _ = textkit.extract_text_lines(path, None, 'x', absorb=False)
        b, _ = textkit.extract_text_lines(path, None, 'x', absorb=True)
    except Exception as e:
        print('卷', rid, '失败', e); continue
    qa = split_q(a); qb = split_q(b)
    tot_a += len(qa); tot_b += len(qb)
    # 逐题比文本（题号对齐）
    da = {q[0]: '\n'.join(q[1]) for q in qa}
    db = {q[0]: '\n'.join(q[1]) for q in qb}
    chg = [k for k in db if k in da and da[k] != db[k]]
    same_q += len([k for k in da if k not in chg])
    diff_q += len(chg)
    nlines_diff = sum(1 for x, y in zip(a, b) if x != y)
    rows.append([rid, len(a), len(b), nlines_diff, len(qa), len(qb), len(chg)])
    print('卷%d 行%d/%d 不同%2d 题%d/%d 题干变%d' % (rid, len(a), len(b), nlines_diff, len(qa), len(qb), len(chg)))

print('合计 题 %d -> %d  题干变化题 %d  未变 %d' % (tot_a, tot_b, diff_q, same_q))
p = r'E:\jin\netclass\data\export\行切块吸附_接入回归_20261212.csv'
with open(p, 'w', encoding='utf-8-sig', newline='') as f:
    w = csv.writer(f)
    w.writerow(['rid', '原行数', '新行数', '不同行数', '原题数', '新题数', '题干变化题数'])
    w.writerows(rows)
print('->', p)

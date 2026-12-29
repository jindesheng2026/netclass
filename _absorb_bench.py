# -*- coding: utf-8 -*-
"""受益面 dry 统计：对「有吸附命中的卷」+「随机对照卷」跑 absorb 前后对比，
统计题数变化（=救回整行题干）、题干变化题数与变长/变短。只读 PDF。"""
import sys, re, csv, json, random, sqlite3
sys.path.insert(0, r'E:\jin\netclass')
import review_kit as RK
import textkit

QNO = re.compile(u'^\\s*(\\d{1,3})\\s*[．.、]')

def split_q(lines):
    qs = []
    cur = None
    for l in lines:
        t = (l or '').strip()
        if not t:
            continue
        m = QNO.match(t)
        if m:
            cur = [m.group(1), [t]]
            qs.append(cur)
        elif cur:
            cur[1].append(t)
    return qs

det = json.load(open(r'E:\jin\netclass\data\export\_rows_expand_det.json', encoding='utf-8'))
hit = sorted(set(d['rid'] for d in det))
conn = sqlite3.connect(r'E:\jin\netclass\data\app.db'); conn.execute('PRAGMA busy_timeout=300000')
allr = [r[0] for r in conn.execute(
    "select id from resources where subject='数学' and parse_status='parsed' and question_count>0")]
random.seed(33)
ctrl = random.sample([x for x in allr if x not in hit], 24)
known = [736586, 737982, 737941]
RIDS = [(rid, 'hit') for rid in hit] + [(rid, 'ctrl') for rid in ctrl] + [(rid, 'known') for rid in known if rid not in hit]
print('卷数', len(RIDS), '其中命中', len(hit), '对照', len(ctrl))

rows = []
sum_a = sum_b = 0
tot_chg = 0; tot_gain = 0; tot_loss = 0; tot_rescue = 0
n_rescue_vol = 0
for rid, kind in RIDS:
    try:
        path = RK.to_pdf(rid)
        a, _ = textkit.extract_text_lines(path, None, 'x', absorb=False)
        b, _ = textkit.extract_text_lines(path, None, 'x', absorb=True)
    except Exception as e:
        print('卷', rid, '失败', e); continue
    qa = split_q(a); qb = split_q(b)
    na, nb = len(qa), len(qb)
    sum_a += na; sum_b += nb
    rescue = max(0, nb - na)
    if rescue:
        n_rescue_vol += 1
    tot_rescue += rescue
    da = {q[0]: '\n'.join(q[1]) for q in qa}
    db = {q[0]: '\n'.join(q[1]) for q in qb}
    chg = [k for k in db if k in da and da[k] != db[k]]
    gain = [k for k in chg if len(db[k]) > len(da[k])]
    loss = [k for k in chg if len(db[k]) < len(da[k])]
    tot_chg += len(chg); tot_gain += len(gain); tot_loss += len(loss)
    rows.append([rid, kind, na, nb, rescue, len(chg), len(gain), len(loss)])

print('题数 %d -> %d（+%d）' % (sum_a, sum_b, sum_b - sum_a))
print('题干变化题 %d  其中变长 %d 变短 %d' % (tot_chg, tot_gain, tot_loss))
print('题数增加卷 %d / %d，共救回题干行 %d' % (n_rescue_vol, len(RIDS), tot_rescue))
p = r'E:\jin\netclass\data\export\行切块吸附_受益面_20261213.csv'
with open(p, 'w', encoding='utf-8-sig', newline='') as f:
    w = csv.writer(f)
    w.writerow(['rid', '类型', '原题数', '新题数', '救回题数', '题干变化题数', '变长', '变短'])
    w.writerows(rows)
print('->', p)

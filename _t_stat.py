# -*- coding: utf-8 -*-
import sys, os, re, sqlite3, random
sys.path.insert(0, r'E:\jin\netclass')
import app as A

IMG = re.compile(u'【IMG:([^】]+)】')
conn = sqlite3.connect(r'E:\jin\netclass\data\app.db')
conn.execute('PRAGMA busy_timeout=300000')

qids = conn.execute("select id,resource_id,stem from questions where pickable=1 and stem like '%【IMG:%' order by id limit 50000").fetchall()
cands = [r for r in qids if len(IMG.findall(r[2])) >= 6]
random.seed(20261212)
samp = random.sample(cands, min(40, len(cands)))
print('多图题总量(抽样池内前5万)', len(cands), '抽', len(samp))

n_tot = n_wmf = n_up = n_cap = 0
ratios = []
with A.app.test_request_context('/'):
    for qid, rid, stem in samp:
        for fn in IMG.findall(stem):
            name = A._media_name(fn)
            path = os.path.join(A.config.MEDIA_DIR, str(rid), name)
            if not os.path.exists(path):
                continue
            n_tot += 1
            try:
                if not A._wmf_is_formula(rid, name):
                    continue
            except Exception:
                continue
            n_wmf += 1
            sh = (A._img_size(rid, fn)[1] or 21)
            old = min(2.6, max(0.8, sh / 16.0))
            new = min(3.2, max(1.25, sh * 1.33 / 15.0))
            if new > old + 0.01:
                n_up += 1
                ratios.append(new / old)
            if abs(new - 3.2) < 1e-6:
                n_cap += 1
print('图总数', n_tot)
print('wmf公式图', n_wmf, '其中变大', n_up, '(%.1f%%)' % (100.0 * n_up / max(1, n_wmf)))
print('触上限3.2em', n_cap, '(%.1f%%)' % (100.0 * n_cap / max(1, n_wmf)))
if ratios:
    ratios.sort()
    print('放大倍数 中位 %.2f  均值 %.2f  最小 %.2f 最大 %.2f'
          % (ratios[len(ratios)//2], sum(ratios)/len(ratios), ratios[0], ratios[-1]))

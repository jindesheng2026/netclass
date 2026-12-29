# -*- coding: utf-8 -*-
"""预演：把卷重解析一遍（不写库），和库内逐位比对，看能不能「同卷同数逐位换字段、ID 不动」"""
import sys, os, sqlite3, time, csv, difflib
ROOT = r'E:\jin\netclass'
sys.path.insert(0, ROOT)
sys.stdout.reconfigure(encoding='utf-8')
import db, parser
DB = r'E:\jin\netclass\data\app.db'
con = sqlite3.connect(DB)
con.row_factory = sqlite3.Row

def sample_rids(k=20):
    rids = [r[0] for r in con.execute(
        "SELECT DISTINCT f.rid FROM quality_flags f JOIN questions q ON q.id=f.qid "
        "WHERE f.flag='issue_r09_stem_onlyopt' AND f.active=1 LIMIT ?", (k,))]
    if len(rids) < k:
        more = [r[0] for r in con.execute(
            "SELECT DISTINCT q.resource_id FROM questions q WHERE q.pickable=1 ORDER BY RANDOM() LIMIT ?",
            (k - len(rids),))]
        rids += more
    return rids

def head(s, n=18):
    return (s or '').replace('\n', ' ').strip()[:n]

def sim(a, b):
    return difflib.SequenceMatcher(None, head(a, 40), head(b, 40)).ratio()

rids = sample_rids(20)
print('样本卷', rids)
out = []
for rid in rids:
    r = db.q1('SELECT * FROM resources WHERE id=?', (rid,))
    if not r:
        continue
    old = con.execute('SELECT id,seq,qtype,stem,options,answer FROM questions WHERE resource_id=? ORDER BY seq',
                      (rid,)).fetchall()
    t0 = time.time()
    try:
        res = parser.parse_resource(dict(r))
        qs = res[1]
    except Exception as e:
        print('  !!', rid, e)
        continue
    n_old, n_new = len(old), len(qs)
    aligned = 0
    for i in range(min(n_old, n_new)):
        if sim(old[i]['stem'], qs[i]['stem']) >= 0.6:
            aligned += 1
    out.append(dict(rid=rid, name=(r['name'] or '')[:40], n_old=n_old, n_new=n_new,
                    same=(n_old == n_new), aligned=aligned,
                    ratio=round(aligned / max(n_old, 1), 3), secs=round(time.time() - t0, 1)))
    print('  %-6s %-3s→%-3s 对齐 %2s/%-2s  %s' % (rid, n_old, n_new, aligned, n_old, out[-1]['name']))
f = os.path.join(r'E:\jin\netclass\data\export', 'R10_重解析对齐预演_%s.csv' % time.strftime('%Y%m%d'))
with open(f, 'w', encoding='utf-8-sig', newline='') as fp:
    w = csv.DictWriter(fp, fieldnames=['rid', 'name', 'n_old', 'n_new', 'same', 'aligned', 'ratio', 'secs'])
    w.writeheader()
    w.writerows(out)
print('写出', f)
print('同数卷', sum(1 for x in out if x['same']), '/', len(out))
print('对齐率>=0.8 的卷', sum(1 for x in out if x['ratio'] >= 0.8), '/', len(out))

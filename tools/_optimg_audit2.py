# -*- coding: utf-8 -*-
"""全库扫 options/answer/analysis 的【IMG:】引用，按 app._media_resolve 同口径判定（含前缀回退）"""
import os, re, csv, sqlite3, collections, sys

APP = r"E:\jin\netclass"
MEDIA = os.path.join(APP, "data", "media")
OUT = os.path.join(APP, "data", "export", "_optimg_audit_20261206.csv")
IMG = re.compile(r'【IMG:([^】]+)】')
PFX = re.compile(r'^(?:p|g|fix_)(\d{1,7})_')


def resolve(rid, fn):
    base_fn = os.path.basename(fn)
    cands = [str(rid)]
    m = PFX.match(base_fn)
    if m and m.group(1) != str(rid):
        cands.append(m.group(1))
    for r in cands:
        for name in (fn, base_fn):
            p = os.path.join(MEDIA, r, name)
            if os.path.isfile(p):
                return p
    return None


con = sqlite3.connect(os.path.join(APP, "data", "app.db"))
rows = []
n_ref = 0
for qid, rid, opts, ans, ana in con.execute(
        "select id, resource_id, options, answer, analysis from questions"):
    for field, txt in (('options', opts), ('answer', ans), ('analysis', ana)):
        if not txt or '【IMG:' not in txt:
            continue
        for fn in IMG.findall(txt):
            n_ref += 1
            p = resolve(rid, fn)
            if p is None:
                rows.append((qid, rid, field, fn, '缺失', ''))
            elif os.path.getsize(p) == 0:
                rows.append((qid, rid, field, fn, '0字节', p))

print("options/answer/analysis 图引用 %d 条" % n_ref)
print("**回退口径下**坏引用 %d 条 / 涉及题 %d" % (len(rows), len({r[0] for r in rows})))
byk = collections.Counter(r[4] for r in rows)
print("   ", dict(byk))
byv = collections.Counter((r[1], r[2]) for r in rows)
for (rid, f), c in byv.most_common(20):
    print("   卷 %-8s %-9s %d" % (rid, f, c))

with open(OUT, 'w', newline='', encoding='utf-8-sig') as f:
    w = csv.writer(f)
    w.writerow(['qid', 'rid', 'field', 'filename', 'kind', 'resolved'])
    w.writerows(rows)
print("->", OUT)
con.close()

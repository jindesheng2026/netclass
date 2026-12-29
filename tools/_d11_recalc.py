# -*- coding: utf-8 -*-
"""用统一特征函数重算两批样本（读缓存文本，秒级）
python tools/_d11_recalc.py
"""
import os, sys, csv
BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(BASE, 'tools'))
import paper_class
OUT = os.path.join(BASE, 'data', 'export')


def recalc(src_csv, ctx_dir, out_csv):
    rows = list(csv.DictReader(open(os.path.join(OUT, src_csv), encoding='utf-8-sig')))
    new = []
    for r in rows:
        f = os.path.join(OUT, ctx_dir, '%s.txt' % r['rid'])
        if not os.path.exists(f):
            continue
        t = open(f, encoding='utf-8').read()
        d = paper_class.feats_of_text(t)
        new.append({'rid': r['rid'], 'name': (r.get('name') or '')[:40], 'y': r['y'], **d})
    with open(os.path.join(OUT, out_csv), 'w', encoding='utf-8-sig', newline='') as fh:
        w = csv.DictWriter(fh, fieldnames=list(new[0].keys()))
        w.writeheader(); w.writerows(new)
    print('%s -> %d 行' % (out_csv, len(new)))


recalc('D11_大样本特征_20261210.csv', '_d11_ctx2', 'D11_大样本特征_20261210.csv')
recalc('D11_特征_20261210.csv', '_d11_ctx', 'D11_特征_20261210.csv')

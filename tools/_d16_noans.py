# -*- coding: utf-8 -*-
"""0 答案卷按「有没有找到答案区」分因"""
import os, json, glob
from collections import Counter
D = r'E:\jin\netclass\data\export\_trace_q7'
c = Counter(); none_n = none_q = has_n = has_q = 0
for fp in glob.glob(os.path.join(D, '*.json')):
    if os.path.basename(fp).startswith('_'):
        continue
    try:
        r = json.load(open(fp, encoding='utf-8'))
    except Exception:
        continue
    nq, na = r.get('nq') or 0, r.get('nans') or 0
    if not nq or na:
        continue
    sl = (r.get('ans') or {}).get('start_line')
    if sl is None:
        none_n += 1; none_q += nq
    else:
        has_n += 1; has_q += nq
        c[(r.get('ans') or {}).get('kind') or '-'] += 1
print('0答案 有题卷：找到答案区 %d 卷/%d 题 | 没找到答案区 %d 卷/%d 题' % (has_n, has_q, none_n, none_q))
print('找到区的分支：', dict(c))

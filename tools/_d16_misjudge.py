# -*- coding: utf-8 -*-
"""173 卷「有关闭/无答案」的卷名特征 + 792 卷 None 抽 6 卷看原文"""
import os, json, glob, re, sqlite3
D = r'E:\jin\netclass\data\export\_trace_q7'
DB = r'E:\jin\netclass\data\app.db'
ANSK = re.compile(u'答案|解析|详解|教师|参考答案')
c = sqlite3.connect(DB)
close_n = close_ansname = 0
none_list = []
found = []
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
    kind = (r.get('ans') or {}).get('kind') or ''
    if sl is not None and '学生版' in kind:
        close_n += 1
        if ANSK.search(r.get('name') or ''):
            close_ansname += 1
    if sl is None:
        none_list.append(r)
print('学生版关答案区 %d 卷，其中卷名带答案/解析/教师字样 %d 卷 (%.0f%%)'
      % (close_n, close_ansname, 100.0 * close_ansname / max(close_n, 1)))
for r in none_list[:6]:
    p = r.get('path') or ''
    print('None卷 rid=%s 名=%s 题%d' % (r['rid'], (r.get('name') or '')[:40], r.get('nq') or 0))

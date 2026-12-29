# -*- coding: utf-8 -*-
import json, collections
det = json.load(open(r'E:\jin\netclass\data\export\_rows_expand_det.json', encoding='utf-8'))
print('改归属总数', len(det))
print('涉及卷', len(set(d['rid'] for d in det)), '涉及页', len(set((d['rid'], d['page']) for d in det)))
sc = collections.Counter()
for d in det:
    for k in (d['sus'].split(';') if d['sus'] else []):
        sc[k] += 1
print('可疑分布', dict(sc))
clean = [d for d in det if not d['sus']]
print('无可疑标记', len(clean), '占比 %.1f%%' % (100.0 * len(clean) / len(det)))
import statistics as st
for k in ('ratio', 'margin', 'ov'):
    v = [d[k] for d in det]
    print(k, 'min %.2f 中位 %.2f max %.2f' % (min(v), st.median(v), max(v)))
# 纯数字/极短这类最可能误
risky = [d for d in det if '极短' in d['sus'] or '纯数字符号' in d['sus'] or '宿主也是碎片行' in d['sus']]
print('高危条目', len(risky))
for d in risky[:12]:
    print(' 卷%d p%d [%s] 宿主[%s] %s->%s  %s' % (d['rid'], d['page'], d['text'], d['host'][:30], d['q_old'], d['q_new'], d['sus']))

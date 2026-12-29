# -*- coding: utf-8 -*-
"""打印指定卷「吸附前后题干变化」的题，逐题对比文本。"""
import sys, re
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

rid = int(sys.argv[1])
nmax = int(sys.argv[2]) if len(sys.argv) > 2 else 9999
path = RK.to_pdf(rid)
a, _ = textkit.extract_text_lines(path, None, 'x', absorb=False)
b, _ = textkit.extract_text_lines(path, None, 'x', absorb=True)
qa = {q[0]: '\n'.join(q[1]) for q in split_q(a)}
qb = {q[0]: '\n'.join(q[1]) for q in split_q(b)}
changed = [k for k in qa if k in qb and qa[k] != qb[k]]
print('卷%d 题干变化 %d 题: %s' % (rid, len(changed), ','.join(changed[:40])))
for k in changed[:nmax]:
    print('\n===== 第%s题 =====' % k)
    print('[改前]\n' + qa[k][:900])
    print('[改后]\n' + qb[k][:900])

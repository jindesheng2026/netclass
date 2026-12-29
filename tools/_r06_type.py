# -*- coding: utf-8 -*-
"""R06 197 条名单分型：是整页扫描图、题内配图、还是 OCR 误报"""
import csv, os, re, sys, json, sqlite3
sys.stdout.reconfigure(encoding='utf-8')
ROOT = r'E:\jin\netclass'
p = os.path.join(ROOT, 'data', 'export', 'R06_题干图含答案_20261210.csv')
rows = list(csv.DictReader(open(p, encoding='utf-8-sig')))
print('名单 %d 条' % len(rows))
c = sqlite3.connect(os.path.join(ROOT, 'data', 'app.db')); c.row_factory = sqlite3.Row
res = {}
for r in rows:
    rid = int(r['卷id'])
    if rid not in res:
        x = c.execute('SELECT id,name,subject,grade,ext FROM resources WHERE id=?', (rid,)).fetchone()
        res[rid] = dict(x) if x else {}
print('涉及 %d 卷' % len(res))
for rid, x in sorted(res.items())[:8]:
    print('  %d %s %s %s %s' % (rid, (x.get('name') or '')[:30], x.get('subject'), x.get('grade'), x.get('ext')))

# 图名模式
pat = {'整页渲染(卷id_p页.png)': 0, '题图(其他png)': 0, '非png': 0}
for r in rows:
    fn = r['图']
    if re.match(r'^%s_p\d+\.png$' % r['卷id'], fn):
        pat['整页渲染(卷id_p页.png)'] += 1
    elif fn.lower().endswith('.png'):
        pat['题图(其他png)'] += 1
    else:
        pat['非png'] += 1
print(pat)

# OCR 片段关键词
kw = {'解析': 0, '答案': 0, '故选': 0, '解': 0, '分析': 0, '详解': 0, '答': 0}
for r in rows:
    t = (r.get('OCR片段') or '')
    for k in kw:
        if k in t:
            kw[k] += 1
print('OCR 关键词命中数', kw)

# 输出分型表
out = []
for r in rows:
    rid = int(r['卷id'])
    x = res.get(rid, {})
    fn = r['图']
    kind = '整页渲染' if re.match(r'^%s_p\d+\.png$' % r['卷id'], fn) else '题图'
    out.append({'题id': r['题id'], '卷id': rid, '卷名': (x.get('name') or '')[:40],
                '学科': x.get('subject'), '年级': x.get('grade'),
                '图名': fn, '图类型': kind,
                '红块数': r['红字块数'], '黑块数': r['黑字块数'], '红字最低位置': r['最下红字位置'],
                '题干尾': r['题干尾'], 'OCR': (r.get('OCR片段') or '')[:60]})
p2 = os.path.join(ROOT, 'data', 'export', 'R06_分型_20261211.csv')
with open(p2, 'w', encoding='utf-8-sig', newline='') as f:
    w = csv.DictWriter(f, fieldnames=list(out[0].keys())); w.writeheader(); w.writerows(out)
print('->', p2)

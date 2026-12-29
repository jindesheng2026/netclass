# -*- coding: utf-8 -*-
"""把池内串题分档：截断后前段还像完整题（A），还是讲义正文/残片（B）。"""
import sys, re, csv
sys.path.insert(0, r'E:\jin\netclass')
import db

QNO = re.compile(u'^\\s*(\\d{1,4})\\s*[.．、]\\s*(?!\\d)(\\S.*)$')
SRC = re.compile(u'[（(]\\s*(19|20)\\d\\d')
START = re.compile(u'(如图|下列|已知|若|计算|求|判断|选择|填空|解答|化简|阅读|观察)')
ASK = re.compile(u'(（\\s*）|\\(\\s*\\)|___|＿＿|求|计算|解答|下列|如图|证明|判断|选择|填空|化简|解方程|画出|作图|多少|千克|厘米|平方|方程|的值为|等于)')

def find_cut(stem, seq):
    try:
        num = int(str(seq).strip() or 0)
    except Exception:
        num = 0
    lines = (stem or '').split('\n')
    for idx, ln in enumerate(lines):
        if idx == 0:
            continue
        s = ln.strip()
        m = QNO.match(s)
        if not m:
            continue
        n2 = int(m.group(1)); body = m.group(2)
        if len(body) < 18 or len(s) > 90:
            continue
        if u'：' in body[:6] or u':' in body[:6]:
            continue
        if not (n2 < num or n2 - num >= 50):
            continue
        if SRC.search(body) or START.match(body):
            head = '\n'.join(lines[:idx]).strip()
            if len(head) < 12:
                return None
            return idx, head, n2, s[:60]
    return None

rows = []
with db.db() as c:
    cur = c.execute("select q.id,q.resource_id,q.seq,q.stem from questions q "
                    "join resources r on r.id=q.resource_id "
                    "where r.subject like '%数学%' and q.pickable=1 and length(q.stem)>40")
    for qid, rid, seq, stem in cur:
        h = find_cut(stem, seq)
        if not h:
            continue
        idx, head, n2, ln = h
        a = bool(ASK.search(head[-70:])) and len(head) >= 25
        rows.append((qid, rid, seq, len(stem), len(head), n2, ln, head, 'A' if a else 'B'))

A = [r for r in rows if r[8] == 'A']
B = [r for r in rows if r[8] == 'B']
print('池内串题 %d 条：A(截后仍像题) %d，B(讲义正文/残片) %d' % (len(rows), len(A), len(B)))
out = r'E:\jin\netclass\data\export\题干串题_分档_20261213.csv'
with open(out, 'w', encoding='utf-8-sig', newline='') as f:
    w = csv.writer(f)
    w.writerow(['档', 'qid', 'rid', 'seq', '原长度', '截后长度', '内嵌题号', '内嵌行', '截后尾部'])
    for r in rows:
        w.writerow([r[8], r[0], r[1], r[2], r[3], r[4], r[5], r[6].replace('\ufffd', '?'),
                    r[7].replace('\n', ' ')[-50:].replace('\ufffd', '?')])
print('清单:', out)
print('\nB 档抽样 6:')
for r in B[:6]:
    print('  q%s rid=%s seq=%s %d→%d | %s' % (r[0], r[1], r[2], r[3], r[4], r[7].replace('\n', ' ')[-62:]))
print('\nA 档抽样 6:')
for r in A[:6]:
    print('  q%s rid=%s seq=%s %d→%d | %s' % (r[0], r[1], r[2], r[3], r[4], r[7].replace('\n', ' ')[-62:]))

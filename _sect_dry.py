# -*- coding: utf-8 -*-
"""§83.6 小节标题断块 dry：同卷 PARSE_SECT=1/0 两遍，比较题数、串题数、尾部含小节标题的题数。"""
import sys, os, re
sys.path.insert(0, r'E:\jin\netclass')
import db, parser

ARG = sys.argv[1] if len(sys.argv) > 1 else '740954,741018,736050,739485,737710,732708,737901,738344,17466,31844'
RIDS = [int(x) for x in ARG.split(',')]
QNO = re.compile(u'^\\s*(\\d{1,4})\\s*[.．、]\\s*(?!\\d)(\\S.*)$')
SRC = re.compile(u'[（(]\\s*(19|20)\\d\\d')
START = re.compile(u'(如图|下列|已知|若|计算|求|判断|选择|填空|解答|化简|阅读|观察)')

def mix(s):
    ne = [x.strip() for x in (s or '').split('\n') if x.strip()]
    for ln in ne[1:]:
        m = QNO.match(ln)
        if not m:
            continue
        n2 = int(m.group(1)); body = m.group(2)
        if len(body) < 18 or len(ln) > 90:
            continue
        if u'：' in body[:6] or u':' in body[:6]:
            continue
        if SRC.search(body) or START.match(body):
            return True
    return False

def tail_sect(s):
    ne = [x.strip() for x in (s or '').split('\n') if x.strip()]
    return bool(ne) and parser._sect_break(ne[-1])

with db.db() as c:
    rs = {r['id']: dict(r) for r in c.execute(
        'select id,path,name,subject,grade,stage from resources where id in (%s)' % ','.join('?' * len(RIDS)),
        RIDS).fetchall()}

for rid in RIDS:
    r = rs.get(rid)
    if not r:
        print('rid=%s 不存在' % rid); continue
    out = {}
    for flag in ('1', '0'):
        os.environ['PARSE_SECT'] = flag
        try:
            out[flag] = parser.parse_resource(r)[1]
        except Exception as e:
            print('rid=%s SECT=%s 异常 %s' % (rid, flag, e)); out[flag] = []
    a, b = out['0'], out['1']
    fa = (len(a), sum(1 for q in a if mix(q.get('stem'))), sum(1 for q in a if tail_sect(q.get('stem'))))
    fb = (len(b), sum(1 for q in b if mix(q.get('stem'))), sum(1 for q in b if tail_sect(q.get('stem'))))
    print('\nrid=%-7s %s' % (rid, (r['name'] or '')[:34]))
    print('  旧 题%-3d 串%-2d 尾含节标题%-2d' % fa)
    print('  新 题%-3d 串%-2d 尾含节标题%-2d' % fb)
    if fb[2]:
        for q in b:
            if tail_sect(q.get('stem')):
                print('    仍尾节 seq=%s: %s' % (q.get('seq'), (q.get('stem') or '').replace('\n', ' ')[-46:]))

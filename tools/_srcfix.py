# -*- coding: utf-8 -*-
"""同源卷交叉校验 · 自动取优（D20）
读 D12_同源卷对，逐题按题面指纹比对，自动在三类差异里取更优的一版并写库：
  A 答案有无   → 有答案版回填无答案版
  B 题干碎片   → 碎片度低的一版替换（长度比 0.6~1.6 才动）
  C 选项残缺   → 项数多的一版补项
用法: python _srcfix.py [--run] [--limit N]
默认 dry run：只统计 + 抽样打印前后对照。
"""
import sys, os, re, csv, json, hashlib, collections, sqlite3, datetime
sys.path.insert(0, r'E:\jin\netclass')
import textkit

DB = r'E:\jin\netclass\data\app.db'
EXP = r'E:\jin\netclass\data\export'
RUN = '--run' in sys.argv
LIM = 0
if '--limit' in sys.argv:
    LIM = int(sys.argv[sys.argv.index('--limit') + 1])
TODAY = datetime.datetime.now().strftime('%Y%m%d')

IMG = re.compile(r'【IMG:[^】]*】')
WS = re.compile(u'[\\s\\u3000]+')
NON = re.compile(u'[^\\u4e00-\\u9fffA-Za-z0-9]')


def fpkey(s):
    n = NON.sub('', WS.sub('', IMG.sub('', s or '')))[:120]
    if len(n) < 4:
        return None
    return int(hashlib.md5(n.encode('utf-8')).hexdigest()[:7], 16)


STOP_ANS = {u'见解析', u'详见解析', u'略', u'答案略', u'无', u'解析见上', u'略解', u'答案', u'解'}


def good_ans(a):
    a = (a or '').strip()
    if not a or a in STOP_ANS:
        return False
    if len(a) < 2 or len(a) > 260:
        return False
    return True


pairs = []
with open(os.path.join(EXP, 'D12_同源卷对_20261210.csv'), encoding='utf-8-sig') as fh:
    for r in csv.DictReader(fh):
        pairs.append((int(r['rid_a']), int(r['rid_b']), float(r['jaccard'])))
print('同源对 %d' % len(pairs))
if LIM:
    pairs = pairs[:LIM]

rids = sorted({a for a, b, j in pairs} | {b for a, b, j in pairs})
print('涉及卷 %d' % len(rids))

c = sqlite3.connect(DB)
c.row_factory = sqlite3.Row
byrid = collections.defaultdict(dict)   # rid -> fp -> row
step = 400
for i in range(0, len(rids), step):
    chunk = rids[i:i + step]
    qs = c.execute('SELECT id,resource_id,stem,answer,options,has_answer,analysis FROM questions WHERE resource_id IN (%s)'
                   % ','.join(str(x) for x in chunk)).fetchall()
    for q in qs:
        k = fpkey(q['stem'])
        if k:
            byrid[q['resource_id']].setdefault(k, q)
    if i and i % 4000 == 0:
        print('  读 %d/%d' % (i, len(rids)))
print('题面索引 卷 %d' % len(byrid))

def nopt(o):
    if not o:
        return 0
    try:
        return len(json.loads(o))
    except Exception:
        return o.count('【IMG:') or o.count('"')

plan = []      # (qid, rid, kind, new_stem, new_answer, new_options, old_*, note)
seen = set()
for a, b, jac in pairs:
    qa, qb = byrid.get(a, {}), byrid.get(b, {})
    for k in set(qa) & set(qb):
        x, y = qa[k], qb[k]
        # A 答案
        ax, ay = (x['answer'] or '').strip(), (y['answer'] or '').strip()
        if ay and not ax and x['id'] not in seen and good_ans(ay) and int(y['has_answer'] or 0) == 1:
            plan.append((x['id'], a, 'A回填答案', x['stem'], ay, x['options'],
                         x['stem'], ax, x['options'], 'from rid=%d' % b))
            seen.add(x['id'])
            continue
        if ax and not ay and y['id'] not in seen and good_ans(ax) and int(x['has_answer'] or 0) == 1:
            plan.append((y['id'], b, 'A回填答案', y['stem'], ax, y['options'],
                         y['stem'], ay, y['options'], 'from rid=%d' % a))
            seen.add(y['id'])
            continue
        # B 题干碎片
        sx, sy = x['stem'] or '', y['stem'] or ''
        fx, fy = textkit._frag_score(sx), textkit._frag_score(sy)
        nx = NON.sub('', WS.sub('', IMG.sub('', sx)))
        ny = NON.sub('', WS.sub('', IMG.sub('', sy)))
        b_ok = ('--b' in sys.argv) and (nx != ny) and 0.7 <= len(sx) / max(len(sy), 1) <= 1.45 and abs(len(sx) - len(sy)) > 6
        if b_ok:
            if fx >= 4 and fy <= 1 and x['id'] not in seen:
                plan.append((x['id'], a, 'B换题干', sy, x['answer'], x['options'],
                             sx, ax, x['options'], 'frag %d→%d from rid=%d' % (fx, fy, b)))
                seen.add(x['id'])
                continue
            if fy >= 4 and fx <= 1 and y['id'] not in seen:
                plan.append((y['id'], b, 'B换题干', sx, y['answer'], y['options'],
                             sy, ay, y['options'], 'frag %d→%d from rid=%d' % (fy, fx, a)))
                seen.add(y['id'])
                continue
        # C 选项
        ox, oy = nopt(x['options']), nopt(y['options'])
        if ox >= 3 and oy < 3 and y['id'] not in seen:
            plan.append((y['id'], b, 'C补选项', y['stem'], y['answer'], x['options'],
                         y['stem'], ay, y['options'], 'opt %d→%d from rid=%d' % (oy, ox, a)))
            seen.add(y['id'])
        elif oy >= 3 and ox < 3 and x['id'] not in seen:
            plan.append((x['id'], a, 'C补选项', x['stem'], x['answer'], y['options'],
                         x['stem'], ax, x['options'], 'opt %d→%d from rid=%d' % (ox, oy, b)))
            seen.add(x['id'])

st = collections.Counter(p[2] for p in plan)
print('自动可采纳 %d 题：%s' % (len(plan), dict(st)))
print('--- 抽样 ---')
for p in plan[:4]:
    qid, rid, kind, ns, na_, no, os_, oa, oo, note = p
    print('#%d rid=%d %s (%s)' % (qid, rid, kind, note))
    if kind == 'B换题干':
        print('   旧: %s' % (os_ or '')[:80].replace('\n', ' '))
        print('   新: %s' % (ns or '')[:80].replace('\n', ' '))
    elif kind == 'A回填答案':
        print('   答案: %r -> %r' % ((oa or '')[:30], (na_ or '')[:30]))
    else:
        print('   选项: %s -> %s' % ((oo or '')[:40], (no or '')[:40]))
b_plan = [p for p in plan if p[2] == 'B换题干'][:3]
for p in b_plan:
    qid, rid, kind, ns, na_, no, os_, oa, oo, note = p
    print('B样例 #%d rid=%d (%s)' % (qid, rid, note))
    print('   旧: %s' % (os_ or '')[:90].replace('\n', ' '))
    print('   新: %s' % (ns or '')[:90].replace('\n', ' '))
c_plan = [p for p in plan if p[2] == 'C补选项'][:4]
for p in c_plan:
    qid, rid, kind, ns, na_, no, os_, oa, oo, note = p
    print('C样例 #%d rid=%d (%s)' % (qid, rid, note))
    print('   旧选项: %s' % (oo or '')[:90].replace('\n', ' '))
    print('   新选项: %s' % (no or '')[:90].replace('\n', ' '))

if not RUN:
    print('（dry run）')
    sys.exit(0)

c.execute('CREATE TABLE IF NOT EXISTS _srcfix_bak_%s (id INTEGER PRIMARY KEY, resource_id INT, kind TEXT, '
          'stem TEXT, answer TEXT, options TEXT, note TEXT)' % TODAY)
for qid, rid, kind, ns, na_, no, os_, oa, oo, note in plan:
    c.execute('INSERT OR REPLACE INTO _srcfix_bak_%s(id,resource_id,kind,stem,answer,options,note) '
              'VALUES(?,?,?,?,?,?,?)' % TODAY, (qid, rid, kind, os_, oa, oo, note))
    c.execute('UPDATE questions SET stem=?, answer=?, options=?, has_answer=? WHERE id=?',
              (ns, na_ or '', no or '', 1 if (na_ or '').strip() else 0, qid))
c.commit()
with open(os.path.join(EXP, 'D20_同源自动取优_%s.csv' % TODAY), 'w', encoding='utf-8-sig', newline='') as fh:
    w = csv.writer(fh)
    w.writerow(['题id', '卷id', '类型', '旧题干', '新题干', '旧答案', '新答案', '说明'])
    for qid, rid, kind, ns, na_, no, os_, oa, oo, note in plan:
        w.writerow([qid, rid, kind, os_, ns, oa, na_, note])
print('已写库 %d 题，备份 _srcfix_bak_%s' % (len(plan), TODAY))

# -*- coding: utf-8 -*-
"""D13 解析器验收回归：改完解析器先跑这批，看 diff 再上全库
python tools/golden_paper_run.py [--verbose]
判定：A 类（稳定卷）任何差异即失败；B 类（已知问题卷）只记录，题数向卷面靠拢算改善
"""
import os, sys, json, csv, re, time
BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, BASE)
import parser
OUT = os.path.join(BASE, 'data', 'export')
GOLD = json.load(open(os.path.join(OUT, 'golden_paper.json'), encoding='utf-8'))
VERB = '--verbose' in sys.argv
ROUTE = '--no-route' not in sys.argv   # 解析器默认已开路由，回归默认也走路由


def snapshot(lines):
    r = None
    if ROUTE:
        import paper_class
        r = paper_class.classify('\n'.join(lines))
    qs = parser.parse_lines(list(lines), keep_num=True, route=r)
    out = []
    for q in qs:
        st = re.sub(r'\s+', ' ', q.get('stem') or '').strip()
        out.append({'head': st[:24], 'tail': st[-24:], 'nopt': len(q.get('options') or []),
                    'qtype': q.get('qtype'), 'has_ans': bool(q.get('has_answer')),
                    'ans': re.sub(r'\s+', ' ', q.get('answer') or '')[:40]})
    return out


fails = []
for g in GOLD:
    lines = open(g['txt'], encoding='utf-8').read().split('\n')
    cur = snapshot(lines)
    diffs = []
    if len(cur) != len(g['items']):
        diffs.append('题数 %d→%d (%+d)' % (len(g['items']), len(cur), len(cur) - len(g['items'])))
    for a, b in zip(g['items'], cur):
        if a['head'] != b['head']:
            diffs.append('题%s 题干头变：%s → %s' % (a['seq'], a['head'][:16], b['head'][:16]))
        if a['nopt'] != b['nopt']:
            diffs.append('题%s 选项 %d→%d' % (a['seq'], a['nopt'], b['nopt']))
        if a['has_ans'] != b['has_ans']:
            diffs.append('题%s 答案归属 %s→%s' % (a['seq'], a['has_ans'], b['has_ans']))
        elif a['ans'] != b['ans']:
            diffs.append('题%s 答案内容变：%s → %s' % (a['seq'], a['ans'][:14], b['ans'][:14]))
    if diffs:
        fails.append({'rid': g['rid'], 'grade': g['grade'], 'n': len(diffs),
                      'first': diffs[:4], 'nq': g['nq'], 'paper': g['paper_nums'],
                      'cur': len(cur)})

A = [g for g in GOLD if g['grade'] == 'A']
B = [g for g in GOLD if g['grade'] == 'B']
failA = [f for f in fails if f['grade'] == 'A']
failB = [f for f in fails if f['grade'] == 'B']
print('golden %d 卷（A %d / B %d）' % (len(GOLD), len(A), len(B)))
print('A 类通过 %d/%d，B 类有差异 %d/%d' % (len(A) - len(failA), len(A), len(failB), len(B)))
for f in fails[:10]:
    print('  [%s] rid=%s 差异%d处：%s' % (f['grade'], f['rid'], f['n'], '；'.join(f['first'][:2])))
    if VERB:
        for x in f['first']:
            print('      ' + x)

if fails:
    wp = os.path.join(OUT, 'golden_paper_fail_%s.csv' % time.strftime('%Y%m%d_%H%M%S'))
    with open(wp, 'w', encoding='utf-8-sig', newline='') as fh:
        w = csv.writer(fh)
        w.writerow(['rid', '档', '差异数', '基线题数', '当前题数', '卷面题号数', '明细'])
        for f in fails:
            w.writerow([f['rid'], f['grade'], f['n'], f['nq'], f['cur'], f['paper'], '；'.join(f['first'])])
    print('失败明细', wp)
print('结论：%s' % ('A 类全部通过 ✓' if not failA else 'A 类有 %d 卷被改动 ✗' % len(failA)))

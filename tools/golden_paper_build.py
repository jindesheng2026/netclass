# -*- coding: utf-8 -*-
"""D13 解析器验收卷（paper golden）：文本质量闸门 -> A 类稳定卷 / B 类已知问题卷
python tools/golden_paper_build.py
"""
import os, sys, json, csv, sqlite3, re, collections
BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, BASE)
import parser, paper_class
OUT = os.path.join(BASE, 'data', 'export')
CTX = {'79': os.path.join(OUT, '_d11_ctx'), '600': os.path.join(OUT, '_d11_ctx2')}
IMG = re.compile(r'【IMG:')
GROUP = re.compile(r'题型[一二三四五六七八九十]|分层练习|基础过关|能力提升|拓展培优|考点[一二三四五六七八九十]')


def quality(text):
    lines = [x.strip() for x in text.split('\n') if x.strip()]
    if not lines:
        return 0, 0, 1
    short = sum(1 for x in lines if len(x) < 8)
    page = sum(1 for x in lines if x in ('页', '第页', '共页') or re.fullmatch(r'[-—\s]*\d{1,3}[-—\s]*', x))
    return round(sum(len(x) for x in lines) / len(lines), 1), round(short / len(lines), 3), page


meta = {}
con = sqlite3.connect(os.path.join(BASE, 'data', 'app.db')).cursor()
for rid, ext, path, name, subj in con.execute('select id,ext,path,name,subject from resources'):
    meta[rid] = {'ext': (ext or '').lower(), 'name': name or '', 'subject': subj or ''}

rows = list(csv.DictReader(open(os.path.join(OUT, 'D11_结构三分类_20261210.csv'), encoding='utf-8-sig')))
pool = []
for r in rows:
    rid = int(r['rid'])
    if rid not in meta:
        continue
    txtp = os.path.join(CTX['600' if r['批次'] == '600训练集' else '79'], '%s.txt' % rid)
    if not os.path.exists(txtp):
        continue
    t = open(txtp, encoding='utf-8').read()
    avglen, shortr, pagec = quality(t)
    pool.append({'rid': rid, 'ext': meta[rid]['ext'], 'cls': r['结构分类'], 'name': meta[rid]['name'],
                 'nq_db': int(r['题号数']), 'img': len(IMG.findall(t)), 'txt': txtp,
                 'avglen': avglen, 'shortr': shortr, 'page': pagec, 't': t})

clean = [p for p in pool if p['avglen'] >= 18 and p['shortr'] <= 0.35
         and p['page'] <= len(p['t'].split('\n')) * 0.06]
print('池 %d 卷，文本质量闸门后 %d 卷' % (len(pool), len(clean)))

gold = []
seen = set()
for p in clean:
    if p['rid'] in seen or not (8 <= p['nq_db'] <= 45):
        continue
    seen.add(p['rid'])
    lines = p['t'].split('\n')
    qs = parser.parse_lines(list(lines), keep_num=True,
                            route=paper_class.classify('\n'.join(lines)))
    ans_start = parser.detect_answer_start(lines)
    body = lines if ans_start is None else lines[:ans_start]
    paper_nums = [int(parser.NUM_LINE.match(x).group(1)) for x in body if parser.NUM_LINE.match(x)]
    delta = len(qs) - len(paper_nums)
    items = []
    for q in qs:
        st = re.sub(r'\s+', ' ', q.get('stem') or '').strip()
        items.append({'seq': q.get('seq'), 'head': st[:24], 'tail': st[-24:],
                      'nopt': len(q.get('options') or []), 'qtype': q.get('qtype'),
                      'has_ans': bool(q.get('has_answer')),
                      'ans': re.sub(r'\s+', ' ', q.get('answer') or '')[:40]})
    choice = [x for x in items if x['qtype'] in ('choice', 'multi')]
    badopt = sum(1 for x in choice if x['nopt'] < 4)
    group = bool(GROUP.search(p['t']))
    probs = []
    if abs(delta) > 2:
        probs.append('题数差%d(%s)' % (delta, '丢题' if delta < 0 else '多切'))
    if badopt:
        probs.append('选项不足4项%d题' % badopt)
    if group:
        probs.append('分组练习结构')
    gold.append({'rid': p['rid'], 'name': p['name'], 'ext': p['ext'], 'cls': p['cls'],
                 'txt': p['txt'], 'grade': 'A' if not probs else 'B', 'problems': probs,
                 'avglen': p['avglen'], 'shortr': p['shortr'],
                 'nq': len(qs), 'nans': sum(1 for x in items if x['has_ans']),
                 'paper_nums': len(paper_nums), 'delta': delta, 'img': p['img'],
                 'confirmed': False, 'items': items})

A = [g for g in gold if g['grade'] == 'A']
B = [g for g in gold if g['grade'] == 'B']
print('A 类稳定卷 %d / B 类已知问题卷 %d' % (len(A), len(B)))
final = []
cellA = collections.defaultdict(list)
for g in A:
    cellA[(g['ext'], g['cls'])].append(g)
for k, v in sorted(cellA.items()):
    final.extend(v[:5])
    print('   A %-7s %-6s 取 %d 卷' % (k[0], k[1], min(5, len(v))))
cellB = collections.defaultdict(list)
for g in B:
    cellB[(g['ext'], g['cls'])].append(g)
for k, v in sorted(cellB.items()):
    final.extend(v[:2])
    print('   B %-7s %-6s 取 %d 卷' % (k[0], k[1], min(2, len(v))))

with open(os.path.join(OUT, 'golden_paper.json'), 'w', encoding='utf-8') as fh:
    json.dump(final, fh, ensure_ascii=False, indent=1)
with open(os.path.join(OUT, 'D13_golden卷清单_20261210.csv'), 'w', encoding='utf-8-sig', newline='') as fh:
    w = csv.writer(fh)
    w.writerow(['rid', '档', 'ext', '结构分类', '解析题数', '卷面题号数', '差额', '有答案',
                '平均行长', '短行率', '问题', '卷名'])
    for g in final:
        w.writerow([g['rid'], g['grade'], g['ext'], g['cls'], g['nq'], g['paper_nums'],
                    g['delta'], g['nans'], g['avglen'], g['shortr'],
                    ' / '.join(g['problems']), g['name'][:40]])
print('最终 golden %d 卷（A %d / B %d）→ golden_paper.json'
      % (len(final), sum(1 for g in final if g['grade'] == 'A'), sum(1 for g in final if g['grade'] == 'B')))

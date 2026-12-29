# -*- coding: utf-8 -*-
"""入库后体检：对 _absorb_bak 覆盖的每条题，用「事后可检测」的坏形态判据复查，
命中者单独回滚（保留同批其它题）。用法: python _absorb_prune.py [apply]"""
import sys, re, json
sys.path.insert(0, r'E:\jin\netclass')
import db

IMG = re.compile(u'【(?:IMG|FIG)[₀-₉]*[:：]([^】]+)】')
SUB = re.compile(u'[\\u2080-\\u2089]')
SUP = re.compile(u'[\\u00b2\\u00b3\\u00b9\\u2070\\u2074-\\u2079\\u207a-\\u207f]')
OPT = re.compile(u'[A-DＡ-Ｄ][．.、]')
JUNK = re.compile(u'(第\\s*\\d+\\s*页|共\\s*\\d+\\s*页|分层练习|考点[一二三四五六七八九十\\d]|题型[一二三四五六七八九十\\d]|专题\\s*\\d|第\\s*\\d+\\s*讲|预习讲义)')
HAN = re.compile(u'[\\u4e00-\\u9fff]')


def norm(t):
    return re.sub(u'[\\s\\u3000]+', '', t or '')


def bad(old, new):
    a, b = old or '', new or ''
    why = []
    if len(OPT.findall(b)) >= 2 and len(OPT.findall(a)) < 2:
        why.append('吞选项行')
    if JUNK.search(b) and not JUNK.search(a):
        why.append('吞页脚/章节')
    # 上标被降成普通数字（2m² → 2m2、ax² → ax2）：吸附后碎片错位，subsup 丢判
    for m in re.finditer(u'([A-Za-z])[\\u00b2\\u00b3]', a):
        if re.search(m.group(1) + u'[23]', b):
            why.append('上标降为数字')
            break
    if len(SUB.findall(b)) > len(SUB.findall(a)) and len(SUP.findall(b)) <= len(SUP.findall(a)):
        why.append('新增下标')
    ib = IMG.findall(b)
    if len(ib) != len(set(ib)):
        why.append('图引用重复')
    return why


def main():
    ap = len(sys.argv) > 1 and sys.argv[1] == 'apply'
    with db.db() as c:
        rows = c.execute('''select b.qid, b.rid, b.stem as o, q.stem as n
                            from _absorb_bak b join questions q on q.id=b.qid''').fetchall()
    rows = [dict(x) for x in rows]
    hits = []
    for r in rows:
        w = bad(r['o'], r['n'])
        if w:
            hits.append((r, w))
    print('体检', len(rows), '命中', len(hits))
    import collections
    print(collections.Counter(x for _, w in hits for x in w))
    for r, w in hits[:12]:
        print('\nrid=%s qid=%s %s' % (r['rid'], r['qid'], ','.join(w)))
        print('  旧:', (r['o'] or '')[:100].replace('\n', ' / '))
        print('  新:', (r['n'] or '')[:100].replace('\n', ' / '))
    if ap and hits:
        qids = [r['qid'] for r, _ in hits]
        with db.db() as c:
            for q in qids:
                c.execute('''UPDATE questions SET
                    stem=(select stem from _absorb_bak b where b.qid=questions.id),
                    options=(select options from _absorb_bak b where b.qid=questions.id),
                    answer=(select answer from _absorb_bak b where b.qid=questions.id),
                    analysis=(select analysis from _absorb_bak b where b.qid=questions.id)
                    WHERE id=?''', (q,))
        with open(r'E:\jin\netclass\data\export\行切块吸附_回滚清单_20261213.csv', 'w',
                  encoding='utf-8-sig', newline='') as f:
            import csv as _c
            w = _c.writer(f)
            w.writerow(['rid', 'qid', '命中判据', '旧题干', '新题干'])
            for r, ww in hits:
                w.writerow([r['rid'], r['qid'], ','.join(ww), (r['o'] or '')[:200], (r['n'] or '')[:200]])
        print('已回滚', len(qids), '题')


main()

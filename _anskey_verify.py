# -*- coding: utf-8 -*-
"""复核已标 is_answer_key=1 的卷：真答案卷 vs 误标（讲练/答案版讲义里其实有完整题目）。

不写库；输出两清单 + 建议阈值统计。
"""
import os, sys, re, csv, sqlite3, collections

BASE = os.path.dirname(os.path.abspath(__file__))
DB = os.path.join(BASE, 'data', 'app.db')

HEAD_ANS = re.compile(u'^\\s*(?:★\\s*)?(?:【\\s*(?:解析|答案|详解|分析|点评|解答)\\s*】|'
                      u'(?:解析|解答|答案|详解|分析|点评|解法[一二三四五]?|证明)[:：]|(?:解|答)[:：]|'
                      u'[（(]\\d+[）)]\\s*(?:解|答|证明|解析))')
# 像「完整题干」的标记
STEM_LIKE = re.compile(u'[？?]|（\\s*）|\\(\\s*\\)|____|__+|下列|选择|填空|判断|计算|求|已知|如图|'
                       u'（\\d{4}|（20\\d{2}|　')
LP = re.compile(u'讲练|讲义|课件|复习|专题')


def stem_like(s):
    s = s or u''
    if HEAD_ANS.search(s):
        return False
    return bool(STEM_LIKE.search(s))


def main():
    c = sqlite3.connect(DB, timeout=180)
    c.row_factory = sqlite3.Row
    st = collections.defaultdict(lambda: {'n': 0, 'like': 0, 'samples': []})
    for r in c.execute("SELECT resource_id AS rid, stem FROM questions WHERE pickable=1"):
        v = st[r['rid']]
        v['n'] += 1
        if stem_like(r['stem']):
            v['like'] += 1
        if len(v['samples']) < 3:
            v['samples'].append((r['stem'] or u'')[:60].replace('\n', u' / '))
    rows = []
    for r in c.execute("SELECT id,name,subject,question_count FROM resources WHERE is_answer_key=1"):
        v = st.get(r['id'], {'n': 0, 'like': 0, 'samples': []})
        n, like = v['n'], v['like']
        ratio = like / float(n) if n else 0.0
        name = r['name'] or u''
        if n <= 2:
            verdict = u'答案卷（几乎无在池题）'
        elif ratio < 0.35:
            verdict = u'答案卷（题面不像题干）'
        elif LP.search(name) or ratio >= 0.55:
            verdict = u'误标：含完整题目，应回滚'
        else:
            verdict = u'待定（0.35~0.55）'
        rows.append((r['id'], name, r['subject'] or u'', n, like, round(ratio, 2), verdict,
                     v['samples'][0] if v['samples'] else u''))
    print(collections.Counter(x[6] for x in rows))
    out = os.path.join(BASE, 'data', 'export', u'答案卷标注复核_20261212.csv')
    with open(out, 'w', newline='', encoding='utf-8-sig') as f:
        w = csv.writer(f)
        w.writerow([u'卷ID', u'卷名', u'学科', u'在池题', u'像题干题', u'像题干比例', u'复核结论', u'题面样例'])
        for x in rows:
            w.writerow(x)
    print(u'清单 -> %s' % out)
    print(u'\n--- 误标样例 ---')
    for x in [r for r in rows if r[6].startswith(u'误标')][:10]:
        print(u'  %s %s | 在池%s 像题干%.0f%% | %r' % (x[0], x[1][:40], x[3], x[5] * 100, x[7][:50]))


if __name__ == '__main__':
    main()

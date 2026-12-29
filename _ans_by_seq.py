# -*- coding: utf-8 -*-
"""数学卷按「题号对齐」从同源答案卷补答案（dry run 先行）。

思路（与「按题干骨架匹配」不同）：答案卷的题面是解答正文，按文本匹配不上；
但答案卷与试卷题序一致，可 答案卷 seq N → 试卷 seq N。
校验规则（宁缺勿错）：
- 选择题：答案必须是 A-D 单字母（或多选 ABD）；
- 填空题/解答：从答案正文里取首个「答案块」——命中 `答案：/【答案】` 优先，
  否则取正文首行首段，且必须是数字/式子形态（含数字，长度≤60，不含「解：答：」长句）；
- 若答案正文以「解：」「证明：」开头（是解题过程），只取其中显式「答案：/∴… = 数值」不取；
  取不到就放弃该题（不写）。

用法：python _ans_by_seq.py [--limit 100] [--apply]
"""
import os, sys, re, csv, json, sqlite3, collections, difflib, argparse, datetime

BASE = os.path.dirname(os.path.abspath(__file__))
DB = os.path.join(BASE, 'data', 'app.db')
OUT = os.path.join(BASE, 'data', 'export', u'数学按题号补答案_dry_20261212.csv')

STRIP = [u'（原卷版）', u'(原卷版)', u'（解析版）', u'(解析版)', u'（教师版）', u'(教师版)',
         u'（学生版）', u'(学生版)', u'（答案版）', u'(答案版)', u'（含答案）', u'(含答案)',
         u'（答案解析）', u'（答案）', u'参考答案及评分标准', u'参考答案', u'答案解析', u'答案', u'解析']
ANS_HEAD = re.compile(u'^\\s*(?:参考答案|答案)\\s*[：:]')
NUM_LIKE = re.compile(u'^[\\-−+]?[0-9]')


def norm(n):
    n = re.sub(r'\.(pdf|docx|doc)$', '', n or '', flags=re.I)
    for s in STRIP:
        n = n.replace(s, '')
    n = re.sub(u'【[^】]*】', '', n)
    n = re.sub(u'（[^）]*版(?:20\\d\\d)?[^）]*）', '', n)
    n = re.sub(u'[（()）\\[\\]【】\\s\\-—_·、，,。.:：]', '', n)
    return n.lower()


def pick_answer(qt, text, nxt_seq):
    """从答案卷该题正文里挑答案；挑不出返回 ''"""
    t = (text or '').strip()
    if not t:
        return ''
    # 截掉串进来的下一题号
    if nxt_seq:
        m = re.search(u'(?<![0-9])%d\\s*[.、．]\\s*(?![0-9])' % nxt_seq, t)
        if m:
            t = t[:m.start()]
    t2 = ANS_HEAD.sub(u'', t)
    if qt in ('choice', 'multi'):
        m = re.match(u'^\\s*([A-D](?:\\s*[A-D]){0,3})(?![A-Za-z])', t2)
        if m:
            return re.sub(u'\\s+', '', m.group(1))
        return ''
    # 填空/解答：只要「答案：」显式块，或整段就是短数值
    m = re.search(u'答案\\s*[：:]\\s*([\\s\\S]{1,60})', t)
    if m:
        cand = m.group(1).split(u'\n')[0].strip()
        cand = cand.strip(u'。；;，,、 ')
        if cand and len(cand) <= 40 and (NUM_LIKE.search(cand) or u'/' in cand or u'°' in cand):
            return cand
    body = t2.split(u'\n')[0].strip()
    body = re.sub(u'（\\s*分\\s*）|\\d+\\s*分', u'', body).strip(u'。；;，,、 ')
    if body and len(body) <= 20 and NUM_LIKE.search(body) and not re.search(u'解|答|证明|因为|所以', body):
        return body
    return ''


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--limit', type=int, default=100)
    ap.add_argument('--ratio', type=float, default=0.2)
    ap.add_argument('--apply', action='store_true')
    a = ap.parse_args()
    c = sqlite3.connect(DB, timeout=180)
    c.row_factory = sqlite3.Row

    qrows = collections.defaultdict(list)
    for r in c.execute("SELECT id,resource_id,seq,stem,qtype,answer FROM questions WHERE pickable=1"):
        qrows[r['resource_id']].append(r)

    # 目标卷：数学、题≥5、答案率<ratio、非答案卷；源卷：同 norm 且 is_answer_key=1 或名字含答案
    ids = c.execute("SELECT id,name,subject,question_count,answer_count,is_answer_key FROM resources WHERE subject='数学'").fetchall()
    g = collections.defaultdict(list)
    for r in ids:
        k = norm(r['name'])
        if len(k) < 6:
            continue
        g[k].append(r)
    plans = []
    for k, lst in g.items():
        src = [x for x in lst if x['is_answer_key'] or re.search(u'答案|解析|评分', x['name'] or '')]
        if not src:
            continue
        s = max(src, key=lambda x: x['answer_count'] or 0)
        for z in lst:
            if z['is_answer_key'] or z['id'] == s['id']:
                continue
            qs = qrows.get(z['id'], [])
            if len(qs) < 5:
                continue
            with_ans = sum(1 for q in qs if (q['answer'] or '').strip())
            if with_ans / float(len(qs)) >= a.ratio:
                continue
            plans.append((z, s))
    print(u'可配对（数学、缺答案、有同源答案卷）%d 卷' % len(plans))
    plans = plans[:a.limit]
    # 源卷题目（含已出池的答案卷题，直接查全表）
    def src_qs(rid):
        return {r['seq']: r for r in c.execute(
            "SELECT id,seq,stem,answer,qtype FROM questions WHERE resource_id=? ORDER BY seq", (rid,))}
    rows_out = []
    stat = collections.Counter()
    for z, s in plans:
        sq = src_qs(s['id'])
        zq = qrows.get(z['id'], [])
        got = 0
        for q in zq:
            if (q['answer'] or '').strip():
                continue
            s2 = sq.get(q['seq']) or sq.get(int(q['seq'] or 0))
            if not s2:
                continue
            txt = (s2['stem'] or '') + u'\n' + (s2['answer'] or '')
            ans = pick_answer(q['qtype'], txt, int(q['seq'] or 0) + 1)
            if not ans:
                stat['挑不出'] += 1
                continue
            got += 1
            rows_out.append((q['id'], z['id'], z['name'][:40], s['id'], q['seq'], q['qtype'],
                            (q['stem'] or '')[:50].replace('\n', ' '), ans, (s2['stem'] or '')[:70].replace('\n', ' ')))
        stat['有产出卷' if got else '无产出卷'] += 1
    print(u'结果:', dict(stat), u'共可回填', len(rows_out), u'条')
    with open(OUT, 'w', newline='', encoding='utf-8-sig') as f:
        w = csv.writer(f)
        w.writerow([u'题ID', u'目标卷', u'目标卷名', u'源卷', u'seq', u'题型', u'题干', u'拟回填答案', u'答案卷原正文'])
        for x in rows_out:
            w.writerow(x)
    print(u'明细 -> %s' % OUT)
    for x in rows_out[:12]:
        print(u'  q%s 卷%s seq%s [%s] %r → %r  |源:%r' % (x[0], x[1], x[4], x[5], x[6][:30], x[7], x[8][:40]))
    if not a.apply:
        print(u'（dry run，未写库）')
        return


if __name__ == '__main__':
    main()

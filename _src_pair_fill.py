# -*- coding: utf-8 -*-
"""同源试卷配对回填：0 答案卷 ← 同源有答案卷（逐题骨架匹配，只补 answer）。

配对：卷名归一化（去掉 原卷版/解析版/教师版/学生版/含答案/【xx】/(xx版) 等）后同名 + 同学科。
回填：目标卷每道题在源卷题里找 stem 骨架最相似的一道，ratio>=0.85 且与第二名差距>=0.05 才收，
      且答案要过 clean_ans（去掉「参考答案：」、截掉串进来的下一题编号、按题型校验）。
只 UPDATE answer，不动 stem，不重切卷。默认 dry run。

用法：
  python _src_pair_fill.py --preview 8
  python _src_pair_fill.py --apply
"""
import argparse
import collections
import csv
import difflib
import json
import os
import re
import sqlite3
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
ROOT = os.path.dirname(os.path.abspath(__file__))
DB = os.path.join(ROOT, 'data', 'app.db')
OUT = os.path.join(ROOT, 'data', 'export', '同源配对回填台账_20261212.csv')

STRIP = [u'（原卷版）', u'(原卷版)', u'（解析版）', u'(解析版)', u'（教师版）', u'(教师版)',
         u'（学生版）', u'(学生版)', u'（答案版）', u'(答案版)', u'（含答案）', u'(含答案)',
         u'（含答案解析）', u'（答案解析）', u'（答案）', u'（详解版）', u'(详解版)',
         u'参考答案及评分标准', u'参考答案', u'答案解析', u'答案', u'解析']
SKEL = re.compile(u'[^0-9A-Za-z\\u4e00-\\u9fff]')


def norm(n):
    n = re.sub(r'\.(pdf|docx|doc)$', '', n or '', flags=re.I)
    for s in STRIP:
        n = n.replace(s, '')
    n = re.sub(u'【[^】]*】', '', n)
    n = re.sub(u'（[^）]*版(?:20\\d\\d)?[^）]*）', '', n)
    n = re.sub(u'[（()）\\[\\]【】\\s\\-—_·、，,。.:：]', '', n)
    return n.lower()


def skel(s):
    return SKEL.sub('', s or '')


def clean_ans(a, nxt, qt):
    a = (a or '').strip()
    a = re.sub(u'^\\s*(参考答案|答案)\\s*[：:]?\\s*', '', a)
    if nxt:
        m = re.search(u'(?<![0-9])%d\\s*[.、．]\\s*(?![0-9])' % nxt, a)
        if m:
            a = a[:m.start()]
    a = a.strip(' \u3000、，,。；;：:')
    a = re.split(u'\\n?(?:【题型|【例|【变式|评卷人|得\\s*分|题型\\s*[一二三四五六七八九十]+)', a)[0].strip()
    if not a or len(a) > 800:
        return ''
    if qt in ('choice', 'multi'):
        return a if re.fullmatch(u'[A-D](\\s*[A-D])*', a) else ''
    return a


def load_qs(c, rid, only_empty=False):
    out = []
    for r in c.execute("SELECT id,seq,stem,options,answer,qtype FROM questions WHERE resource_id=? AND pickable=1 ORDER BY seq", (rid,)):
        try:
            o = json.loads(r['options'] or '[]')
        except Exception:
            o = []
        qt = r['qtype'] or ('choice' if isinstance(o, list) and len(o) >= 2 else 'fill')
        out.append({'id': r['id'], 'seq': r['seq'], 'stem': r['stem'] or '',
                    'sk': skel(r['stem']), 'answer': r['answer'] or '', 'qtype': qt})
    if only_empty:
        out = [q for q in out if not q['answer']]
    return out


def match_pair(c, zrid, srid):
    Z = load_qs(c, zrid, only_empty=True)
    S = load_qs(c, srid)
    S = [q for q in S if q['answer'] and len(q['sk']) >= 8]
    if not Z or not S:
        return [], 0
    got = []
    for z in Z:
        if len(z['sk']) < 8:
            continue
        scored = []
        for s in S:
            if abs(len(s['sk']) - len(z['sk'])) > 8:
                continue
            r = difflib.SequenceMatcher(None, z['sk'], s['sk']).ratio()
            if r >= 0.86:
                scored.append((r, s))
        scored.sort(key=lambda x: -x[0])
        if not scored or scored[0][0] < 0.88:
            continue
        if len(scored) > 1 and scored[0][0] - scored[1][0] < 0.06:
            continue
        a = clean_ans(scored[0][1]['answer'], int(z['seq'] or 0) + 1, z['qtype'])
        if a:
            got.append((z['id'], z['seq'], z['stem'][:45], a, round(scored[0][0], 3), srid))
    return got, len(Z)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--apply', action='store_true')
    ap.add_argument('--preview', type=int, default=0)
    a = ap.parse_args()
    c = sqlite3.connect(DB)
    c.row_factory = sqlite3.Row
    rows = c.execute("SELECT id,name,subject,question_count,answer_count,is_answer_key FROM resources").fetchall()
    agg = {}
    for rid, n, h in c.execute("SELECT resource_id,COUNT(*) n,SUM(CASE WHEN answer IS NOT NULL AND answer<>'' THEN 1 ELSE 0 END) h "
                               "FROM questions WHERE pickable=1 GROUP BY resource_id"):
        agg[rid] = (n, h)
    g = collections.defaultdict(list)
    for r in rows:
        k = norm(r['name'])
        if len(k) < 6:
            continue
        g[(k, r['subject'] or '')].append(r)
    plans = []
    for key, lst in g.items():
        zs = [x for x in lst if agg.get(x['id'], (0, 0))[0] >= 3 and agg.get(x['id'], (0, 0))[1] == 0
              and not x['is_answer_key'] and not re.search(u'答案|解析|评分', x['name'] or '')]
        ss = [x for x in lst if agg.get(x['id'], (0, 0))[1] >= 3]
        if not zs or not ss:
            continue
        sbest = max(ss, key=lambda x: agg.get(x['id'], (0, 0))[1])
        for z in zs:
            nz = agg.get(z['id'], (0, 0))[0]
            ns = agg.get(sbest['id'], (0, 0))[0]
            if abs(nz - ns) > 2:
                continue   # 同名不同套（练习册常见多个版本），题数差大就不同源
            plans.append((z['id'], sbest['id'], z['name'][:44], sbest['name'][:44]))
    print('可配对卷 %d 对（涉 %d 卷组）' % (len(plans), len(g)))
    if a.preview:
        plans = plans[:a.preview]
    stat = collections.Counter()
    results = []
    for zrid, srid, zn, sn in plans:
        got, nz = match_pair(c, zrid, srid)
        if not got:
            stat['无匹配'] += 1
            continue
        stat['有匹配'] += 1
        results.append((zrid, srid, zn, sn, got))
        if a.preview:
            print('--- 目标卷%d %s  ← 源卷%d %s  匹配 %d/%d' % (zrid, zn, srid, sn, len(got), nz))
            for x in got[:5]:
                print('    q%d seq%s %r -> %r (r=%.2f)' % (x[0], x[1], x[2], x[3][:40], x[4]))
    print('结果:', dict(stat), '可回填卷', len(results), '题', sum(len(x[4]) for x in results))
    if a.apply and results:
        c.execute("""CREATE TABLE IF NOT EXISTS _src_pair_bak AS
            SELECT q.id qid,q.resource_id rid,q.answer,datetime('now') at FROM questions q WHERE 0""")
        n = 0
        with open(OUT, 'w', newline='', encoding='utf-8-sig') as f:
            w = csv.writer(f)
            w.writerow([u'题ID', u'目标卷', u'源卷', u'seq', u'题干', u'回填答案', u'相似度'])
            for zrid, srid, zn, sn, got in results:
                for qid, seq, stem, ans, r, srid2 in got:
                    c.execute("INSERT INTO _src_pair_bak(qid,rid,answer,at) SELECT id,resource_id,answer,datetime('now') FROM questions WHERE id=?", (qid,))
                    c.execute("UPDATE questions SET answer=? WHERE id=?", (ans, qid))
                    c.execute("UPDATE resources SET answer_count=(SELECT COUNT(*) FROM questions WHERE resource_id=?1 AND answer IS NOT NULL AND answer<>'') WHERE id=?1", (zrid,))
                    w.writerow([qid, zrid, srid, seq, stem, ans[:200], r])
                    n += 1
        c.commit()
        print('已写答案 %d 条 -> %s' % (n, OUT))


if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    main()

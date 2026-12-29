# -*- coding: utf-8 -*-
"""数学卷「定向补抽」:只补 answer，从本卷自己的答案区按 seq 回填，不改 stem。

与 _ans_zone_fill.fill_volume 同源，区别：
- 不限「卷名含答案」，而是按「数学 + 答案率低」挑；
- 保留已有答案，只补空答案；
- 输出 dry CSV：题干 + 拟补答案 + 答案区原文，供人工核对准确率；
- 带结构性校验（选择字母必须在选项范围；填空数值形态）。

用法：python _math_ans_zone.py [--limit 100] [--maxans 0.2] [--apply]
"""
import os, re, sys, csv, json, argparse, collections, sqlite3

ROOT = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, ROOT)
DB = os.path.join(ROOT, 'data', 'app.db')
MEDIA = os.path.join(ROOT, 'data', 'media')
OUT = os.path.join(ROOT, 'data', 'export', u'数学定向补抽_dry_20261212.csv')
OUT_STAT = os.path.join(ROOT, 'data', 'export', u'数学定向补抽_卷状态_20261212.csv')

import _ans_zone_fill as AZ
import textkit
import parser as P


def zone_text(lines, n=40):
    return u' ⏎ '.join((x or '').strip()[:70] for x in lines[:n] if x and x.strip())


def check(qt, ans, opts):
    """结构校验：不通过返回 ''"""
    a = (ans or '').strip()
    if not a:
        return ''
    if qt in ('choice', 'multi'):
        if not re.fullmatch(u'[A-D](\\s*[A-D])*', a):
            return ''
        letter = a.split()[0]
        nopt = 0
        try:
            nopt = len(json.loads(opts or '[]'))
        except Exception:
            nopt = 0
        if nopt and ord(letter) - 65 >= nopt:
            return ''
        return a
    if len(a) > 40:
        return ''
    if not (re.search(u'[0-9]', a) or u'/' in a or u'°' in a or re.search(u'[a-zA-Z]\\S*=', a)):
        return ''
    return a


def vol(conn, rid):
    row = conn.execute("SELECT * FROM resources WHERE id=?", (rid,)).fetchone()
    md = os.path.join(MEDIA, str(rid))
    os.makedirs(md, exist_ok=True)
    try:
        lines = textkit.extract_text_lines(row['path'], md, 'az%d' % rid)[0]
    except Exception as e:
        return ('extract_fail', str(e)[:60], [], [])
    lines = [x for x in lines if x and x.strip()]
    ai = P.detect_answer_start(lines)
    if ai is None:
        return ('no_zone', u'未找到答案区', lines, [])
    ans_lines = lines[ai:]
    if len(ans_lines) < 3:
        return ('zone_short', u'答案区过短', lines, [])
    # 保留已有答案：自己组装 qs，原答案留痕
    rows = conn.execute("SELECT id,seq,stem,options,answer,qtype FROM questions WHERE resource_id=? AND pickable=1 ORDER BY seq", (rid,)).fetchall()
    if not rows:
        return ('no_q', u'无在池题', lines, [])
    qs, had = [], {}
    for r in rows:
        try:
            o = r['options'] or '[]'
        except Exception:
            o = '[]'
        qt = r['qtype'] or AZ.qtype_of(r['stem'], json.loads(o) if o else [])
        had[r['id']] = (r['answer'] or '').strip()
        qs.append({'id': r['id'], 'seq': r['seq'], '_num': int(r['seq'] or 0), '_sec': 1,
                   'stem': r['stem'] or '', 'options': o, 'answer': '', 'analysis': '',
                   'qtype': qt, 'points': None})
    got = {}
    for fn, kw in (('_merge_compact_answers', {}), ('_merge_table_answers', {}),
                   ('_merge_inline_key_answers', {}), ('_merge_block_answers', {'loose': True})):
        try:
            getattr(P, fn)(qs, ans_lines, **kw)
        except Exception:
            pass
        for q in qs:
            if q.get('answer') and q['id'] not in got:
                a2 = AZ.clean_ans(q['answer'], q['_num'] + 1, q['qtype'])
                a2 = check(q['qtype'], a2, q.get('options'))
                if a2:
                    got[q['id']] = a2
    out = []
    for q in qs:
        if had[q['id']]:
            continue
        out.append((q['id'], q['seq'], q['qtype'], q['stem'], got.get(q['id'], '')))
    return ('ok', u'缺%d 可补%d' % (len(out), sum(1 for x in out if x[4])), lines, out)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--limit', type=int, default=100)
    ap.add_argument('--maxans', type=float, default=0.2)
    ap.add_argument('--apply', action='store_true')
    a = ap.parse_args()
    conn = sqlite3.connect(DB, timeout=180)
    conn.row_factory = sqlite3.Row
    vids = conn.execute("""SELECT id,name,question_count,answer_count FROM resources
        WHERE subject='数学' AND COALESCE(is_answer_key,0)=0 AND COALESCE(dup_of,0)=0
          AND question_count>=5 AND parse_status IS NOT NULL ORDER BY id""").fetchall()
    todo = []
    for v in vids:
        ac, qc = v['answer_count'] or 0, v['question_count'] or 0
        if qc and ac / float(qc) < a.maxans:
            todo.append(v)
    print(u'数学答案率<%.0f%% 的卷 %d 卷，取前 %d 卷 dry' % (a.maxans * 100, len(todo), a.limit))
    todo = todo[:a.limit]
    rows, stat, vols = [], collections.Counter(), []
    for v in todo:
        st, msg, lines, out = vol(conn, v['id'])
        stat[st] += 1
        nb = sum(1 for x in out if x[4])
        vols.append((v['id'], v['name'][:44], v['question_count'], len(out), nb, st, msg))
        if not out:
            continue
        zt = zone_text(lines[len(lines) - len(lines):] if False else lines)  # 占位
        for qid, seq, qt, stem, ans in out:
            if not ans:
                continue
            rows.append((qid, v['id'], v['name'][:40], seq, qt,
                         (stem or '')[:70].replace('\n', ' '), ans, st))
    print(u'卷状态:', dict(stat))
    print(u'可补题条数:', len(rows))
    with open(OUT, 'w', newline='', encoding='utf-8-sig') as f:
        w = csv.writer(f)
        w.writerow([u'题ID', u'卷ID', u'卷名', u'seq', u'题型', u'题干', u'拟补答案', u'状态'])
        for x in rows:
            w.writerow(x)
    with open(OUT_STAT, 'w', newline='', encoding='utf-8-sig') as f:
        w = csv.writer(f)
        w.writerow([u'卷ID', u'卷名', u'题数', u'缺答案数', u'可补数', u'状态', u'备注'])
        for x in vols:
            w.writerow(x)
    print(u'明细 -> %s' % OUT)
    print(u'卷状态 -> %s' % OUT_STAT)
    for x in rows[:14]:
        print(u'  q%s 卷%s seq%s [%s] %r → %r' % (x[0], x[1], x[3], x[4], x[5][:36], x[6]))


if __name__ == '__main__':
    main()

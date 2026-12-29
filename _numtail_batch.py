# -*- coding: utf-8 -*-
u"""题号后置脏卷批量重建：逐卷重建 + 四指标评分 + 变差自动回滚"""
import sqlite3, sys, json, re, time, argparse, contextlib, io, collections, csv
sys.stdout.reconfigure(encoding='utf-8')
import db, parse_v2
ap = argparse.ArgumentParser()
ap.add_argument('--apply', action='store_true')
ap.add_argument('--n', type=int, default=10)
ap.add_argument('--subject', default=u'数学')
ap.add_argument('--minhit', type=int, default=3)   # 卷内至少几题题号后置才算脏卷
ap.add_argument('--exts', default='')               # 如 doc,docx，空=不限
a = ap.parse_args()
IMG = re.compile(u'【(?:IMG|FIG)[^】]*】')
CJK = re.compile(u'[\u4e00-\u9fff]')
COLS = ['id', 'resource_id', 'seq', 'qtype', 'stem', 'options', 'answer', 'analysis', 'points', 'score',
        'difficulty', 'images', 'has_answer', 'opts_bad', 'cond_bad', 'cond_reason', 'pickable', 'kp',
        'txt_bad', 'txt_reason', 'sub', 'src_seq', 'diff_score', 'diff_star', 'is_final']
c = sqlite3.connect(r'data\app.db', timeout=300); c.row_factory = sqlite3.Row

def numtail(qs):
    n = 0
    for q in qs:
        lines = (q.get('stem') or u'').split(u'\n')
        for l in lines[1:]:
            m = re.match(u'^\\s*(\\d{1,3})\\s*[．.、]\\s*(\\S.*)', l)
            if m and not m.group(2)[:1].isdigit() and len(m.group(2).strip()) > 2:
                n += 1; break
    return n

def cjk(qs):
    return sum(len(CJK.findall(IMG.sub(u'', q.get('stem') or u''))) for q in qs)

# 候选卷：该学科、题号后置命中 >= minhit、有原文件
pick = collections.Counter()
for r in c.execute("""SELECT q.resource_id, q.stem FROM questions q JOIN resources r ON r.id=q.resource_id
 WHERE q.pickable=1 AND r.subject=?""" , (a.subject,)):
    lines = (r['stem'] or u'').split(u'\n')
    for l in lines[1:]:
        m = re.match(u'^\\s*(\\d{1,3})\\s*[．.、]\\s*(\\S.*)', l)
        if m and not m.group(2)[:1].isdigit() and len(m.group(2).strip()) > 2:
            pick[r['resource_id']] += 1; break
cands = [rid for rid, n in pick.most_common() if n >= a.minhit]
if a.exts.strip():
    ok = set(x.strip().lower().lstrip('.') for x in a.exts.split(','))
    keep = []
    for rid in cands:
        e = c.execute('SELECT ext FROM resources WHERE id=?', (rid,)).fetchone()
        if e and (e['ext'] or '').lower().lstrip('.') in ok:
            keep.append(rid)
    cands = keep
cands = cands[:a.n]
print('候选卷 %d（%s，命中>=%d），本次处理 %d 卷' % (len(pick), a.subject, a.minhit, len(cands)))

def snapshot(rid):
    rows = c.execute('SELECT * FROM questions WHERE resource_id=?', (rid,)).fetchall()
    return [dict(x) for x in rows]

def rollback(rid, before):
    c.execute('DELETE FROM questions WHERE resource_id=?', (rid,))
    for p in before:
        vals = [p.get(k) for k in COLS]
        c.execute('INSERT INTO questions(%s) VALUES(%s)' % (','.join(COLS), ','.join('?' * len(COLS))), vals)
    c.commit()

results = []
for rid in cands:
    nm = c.execute('SELECT name,ext FROM resources WHERE id=?', (rid,)).fetchone()
    before = snapshot(rid)
    b_pick = [x for x in before if x['pickable'] == 1]
    b_nt, b_cjk = numtail(b_pick), cjk(b_pick)
    b_ans = sum(1 for x in b_pick if x['has_answer'])
    print('-' * 66)
    print('卷%s %s | 重建前 在池%d 后置%d 中文字%d 答案%d' %
          (rid, (nm['name'] if nm else '')[:38], len(b_pick), b_nt, b_cjk, b_ans))
    if not a.apply:
        results.append((rid, nm['name'] if nm else '', len(b_pick), b_nt, b_cjk, b_ans, '', '', '', '', 'dry'))
        continue
    c.execute('CREATE TABLE IF NOT EXISTS _numtail_rb_bak(qid INT, rid INT, payload TEXT, at TEXT)')
    for p in before:
        c.execute('INSERT OR REPLACE INTO _numtail_rb_bak VALUES(?,?,?,?)',
                  (p['id'], rid, json.dumps(p, ensure_ascii=False), time.strftime('%Y-%m-%d %H:%M')))
    c.commit()
    buf = io.StringIO()
    try:
        with contextlib.redirect_stdout(buf):
            res = parse_v2.parse_paper(rid)
        log = buf.getvalue()
    except Exception as e:
        log = buf.getvalue() + ' EXC ' + str(e); res = {'ok': False, 'msg': str(e)}
    blk = 0
    m = re.search(u'block (\\d+) 题', log)
    if m:
        blk = int(m.group(1))
    after = snapshot(rid)
    a_pick = [x for x in after if x['pickable'] == 1]
    a_nt, a_cjk = numtail(a_pick), cjk(a_pick)
    a_ans = sum(1 for x in a_pick if x['has_answer'])
    print('  重建后 在池%d 后置%d 中文字%d 答案%d | gate block %d | %s' %
          (len(a_pick), a_nt, a_cjk, a_ans, blk, res.get('msg') or res.get('status')))
    reasons = []
    if not res.get('ok'):
        reasons.append('重建失败')
    if b_cjk and a_cjk < b_cjk * 0.90:
        reasons.append('题干中文字数掉%.0f%%' % (100 - 100.0 * a_cjk / b_cjk))
    if b_ans and a_ans < b_ans * 0.90:
        reasons.append('答案数降%.0f%%' % (100 - 100.0 * a_ans / b_ans))
    if blk > 0 and len(a_pick) < len(b_pick) * 0.60:
        reasons.append('闸门挡掉%.0f%%' % (100 - 100.0 * len(a_pick) / len(b_pick)))
    if a_nt > b_nt * 0.5:
        reasons.append('后置未改善')
    verdict = '采用' if not reasons else '回滚'
    if reasons:
        rollback(rid, before)
        print('  -> 回滚：%s（已在池 %d）' % (u'、'.join(reasons),
                                         c.execute('SELECT COUNT(*) FROM questions WHERE resource_id=? AND pickable=1',
                                                   (rid,)).fetchone()[0]))
    else:
        print('  -> 采用（后置 %d->%d）' % (b_nt, a_nt))
    results.append((rid, nm['name'] if nm else '', len(b_pick), b_nt, b_cjk, b_ans,
                    len(a_pick), a_nt, a_cjk, (u'、'.join(reasons) or u'—'), verdict))

p = r'data\export\题号后置_重建台账_20261212.csv'
with open(p, 'w', newline='', encoding='utf-8-sig') as f:
    w = csv.writer(f)
    w.writerow([u'卷ID', u'卷名', u'原在池', u'原后置', u'原中文字', u'原答案', u'新在池', u'新后置', u'新中文字', u'回滚原因', u'结论'])
    for r in results:
        w.writerow([r[0], (r[1] or '')[:60], r[2], r[3], r[4], r[5], r[6], r[7], r[8], r[9], r[10]])
print('\n台账 ->', p)
print('全库在池', c.execute('SELECT COUNT(*) FROM questions WHERE pickable=1').fetchone()[0])

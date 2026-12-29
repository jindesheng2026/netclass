# -*- coding: utf-8 -*-
u"""整卷无答案卷：按同目录/同源答案文件配对回填"""
import sqlite3, sys, re, json, time, argparse, collections, csv
sys.stdout.reconfigure(encoding='utf-8')
import answer_index

ap = argparse.ArgumentParser()
ap.add_argument('--apply', action='store_true')
ap.add_argument('--minq', type=int, default=3)
ap.add_argument('--n', type=int, default=0)
ap.add_argument('--subject', default='')
a = ap.parse_args()
c = sqlite3.connect(r'data\app.db', timeout=300); c.row_factory = sqlite3.Row

rows = c.execute("""SELECT q.id,q.resource_id,q.seq,q.qtype,q.stem,q.answer,q.has_answer,
       r.path,r.name,r.subject,r.is_answer_key
 FROM questions q JOIN resources r ON r.id=q.resource_id WHERE q.pickable=1""").fetchall()
if a.subject:
    rows = [r for r in rows if r['subject'] == a.subject]

vol = collections.OrderedDict()
for r in rows:
    vol.setdefault(r['resource_id'], []).append(dict(r))

# 整卷无答案：卷内在池题 >= minq 且全部 has_answer=0，且自身不是答案卷
cands = []
for rid, qs in vol.items():
    if len(qs) < a.minq:
        continue
    if qs[0]['is_answer_key']:
        continue
    if any(x['has_answer'] or (x['answer'] or '').strip() for x in qs):
        continue
    cands.append((rid, qs))
print('整卷无答案候选卷', len(cands), '题', sum(len(q) for _, q in cands))
if a.n:
    cands = cands[:a.n]

hit_vol = 0; hit_q = 0; plan = []; used_files = collections.Counter()
for rid, qs in cands:
    path = qs[0]['path']
    try:
        ans, used = answer_index.answers_for(path, qs)
    except Exception as e:
        plan.append((rid, qs[0]['name'], 0, 0, u'异常:' + str(e)[:40], '')); continue
    if ans:
        hit_vol += 1; hit_q += len(ans)
        for f in used:
            used_files[f.rsplit('\\', 1)[-1]] += 1
        plan.append((rid, qs[0]['name'], len(qs), len(ans), u'配到答案', (used[0].rsplit('\\', 1)[-1] if used else '')))
    else:
        plan.append((rid, qs[0]['name'], len(qs), 0, u'无同源答案', ''))

print('可配对卷 %d（%.1f%%），题 %d' % (hit_vol, 100.0 * hit_vol / max(1, len(cands)), hit_q))
print('最常用的答案文件:', dict(used_files.most_common(5)))
print()
for p in [x for x in plan if x[4] == u'配到答案'][:8]:
    print('--- 卷%s %s | %d/%d 题' % (p[0], (p[1] or '')[:40], p[3], p[2]))
    rid = p[0]
    qq = [x for x in vol[rid] if x['has_answer'] == 0]
    try:
        ans, _ = answer_index.answers_for(qq[0]['path'], qq)
    except Exception:
        ans = {}
    for x in qq[:3]:
        print('    seq%s %r -> %r' % (x['seq'], re.sub(u'\n', u'|', x['stem'] or '')[:56], ans.get(x['seq'])))

pth = r'data\export\整卷无答案_配对清单_20261212.csv'
with open(pth, 'w', newline='', encoding='utf-8-sig') as f:
    w = csv.writer(f); w.writerow([u'卷ID', u'卷名', u'在池题', u'配到答案题', u'结果', u'答案文件'])
    for p in plan:
        w.writerow([p[0], (p[1] or '')[:60], p[2], p[3], p[4], p[5]])
print('清单 ->', pth)

if not a.apply:
    print('（dry run）'); sys.exit(0)
c.execute('CREATE TABLE IF NOT EXISTS _anspair_bak_20261212(qid INT, rid INT, payload TEXT, src TEXT, at TEXT)')
now = time.strftime('%Y-%m-%d %H:%M')
n_set = 0
for rid, qs in cands:
    path = qs[0]['path']
    try:
        ans, used = answer_index.answers_for(path, qs)
    except Exception:
        continue
    if not ans:
        continue
    src = used[0].rsplit('\\', 1)[-1] if used else ''
    for q in qs:
        v = ans.get(q['seq'])
        if not v:
            continue
        c.execute('INSERT OR REPLACE INTO _anspair_bak_20261212 VALUES(?,?,?,?,?)',
                  (q['id'], rid, json.dumps(q, ensure_ascii=False), src, now))
        c.execute('UPDATE questions SET answer=?, has_answer=1 WHERE id=?', (v, q['id']))
        n_set += 1
c.commit()
print('已回填 %d 题 / %d 卷' % (n_set, hit_vol))
print('全库有答案题', c.execute('SELECT COUNT(*) FROM questions WHERE pickable=1 AND has_answer=1').fetchone()[0])

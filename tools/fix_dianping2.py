# -*- coding: utf-8 -*-
"""第二轮：按 seq 对齐 + 旧点评文字子串校验，补上第一轮配对失败的题（24aq）

第一轮用「stem 前 16 字」配对，题干被裁图/重切的题配不上（如「如图所示。」被换掉）。
本轮改用 seq 对齐，并要求旧 analysis 正文是新 analysis 的子串（说明是同一题），
过不了校验的一律跳过，宁可不改。

用法:
  python tools/fix_dianping2.py --dry --ext .docx,.pdf
  python tools/fix_dianping2.py --run --ext .docx,.pdf
  python tools/fix_dianping2.py --run --ext .doc --jobs 1      # .doc 走 Word COM
"""
import os, sys, json, time, sqlite3, argparse, re, traceback, multiprocessing as mp

ROOT = r'E:\jin\netclass'
os.chdir(ROOT); sys.path.insert(0, ROOT)
DB = os.path.join(ROOT, 'data', 'app.db')


def norm(s):
    return re.sub(r'[\s\u3000]+', '', s or '')


def _work(item):
    rid, _ = item
    try:
        import db, parser
        r = dict(db.q1('SELECT * FROM resources WHERE id=?', (rid,)))
        if not r or not os.path.exists(r['path']):
            return {'id': rid, 'status': 'missing', 'res': []}
        st, qs, msg, qu = parser.parse_resource(r)
        return {'id': rid, 'status': st,
                'res': [{'seq': x.get('seq'),
                         'analysis': (x.get('analysis') or '')[:1500]} for x in qs]}
    except Exception as e:
        return {'id': rid, 'status': 'error', 'res': [], 'msg': str(e),
                'tb': traceback.format_exc()[-300:]}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--dry', action='store_true')
    ap.add_argument('--run', action='store_true')
    ap.add_argument('--ext', default='.docx,.pdf')
    ap.add_argument('--jobs', type=int, default=6)
    ap.add_argument('--limit', type=int, default=0)
    a = ap.parse_args()
    exts = tuple(x.strip() for x in a.ext.split(',') if x.strip())

    conn = sqlite3.connect(DB)
    ph = ','.join(['?'] * len(exts))
    rows = conn.execute(
        "SELECT q.id,q.resource_id,q.seq,q.analysis FROM questions q "
        "JOIN resources r ON r.id=q.resource_id "
        "WHERE q.analysis LIKE '【点评】%' AND length(trim(q.analysis))<60 "
        "AND r.ext IN (" + ph + ")", exts).fetchall()
    print('目标题 %d 道，涉及卷 %d 份（%s）' % (
        len(rows), len(set(r[1] for r in rows)), ','.join(exts)), flush=True)
    byres = {}
    for qid, rid, seq, ana in rows:
        byres.setdefault(rid, []).append((qid, seq, ana))
    items = sorted(byres.items())
    if a.limit:
        items = items[:a.limit]

    t0 = time.time()
    stats = {'vol': 0, 'try': 0, 'ok': 0, 'bad': 0, 'short': 0}
    bak, pend, ex = [], [], []
    with mp.Pool(a.jobs) as pool:
        for out in pool.imap_unordered(_work, items, chunksize=1):
            stats['vol'] += 1
            if out['status'] in ('error', 'missing'):
                pend.append({'id': out['id'], 'why': out['status'], 'msg': out.get('msg')})
                continue
            newmap = {}
            for q in out['res']:
                newmap.setdefault(q['seq'], []).append(q['analysis'])
            for qid, seq, old in byres[out['id']]:
                stats['try'] += 1
                cands = []
                for s in (seq, seq - 1, seq + 1):
                    cands += newmap.get(s) or []
                o = norm(old).replace('【点评】', '')
                key = o[:12]
                hit = None
                for c in cands:
                    if key and key in norm(c):
                        hit = c
                        break
                if hit is None:
                    stats['bad'] += 1
                    pend.append({'id': out['id'], 'qid': qid, 'seq': seq,
                                 'why': 'seq 候选里找不到旧点评文字'})
                    continue
                if len(hit) < len(old) + 15:
                    stats['short'] += 1
                    continue
                stats['ok'] += 1
                bak.append({'id': qid, 'analysis': old, 'answer': None})
                if len(ex) < 6:
                    ex.append((qid, old, hit))
                if a.run:
                    conn.execute('UPDATE questions SET analysis=? WHERE id=?', (hit, qid))
            if stats['vol'] % 50 == 0:
                print('  ...%d/%d 卷 试%d 成%d 败%d 太短%d %.0fs' % (
                    stats['vol'], len(items), stats['try'], stats['ok'],
                    stats['bad'], stats['short'], time.time() - t0), flush=True)
    if a.run:
        conn.commit()
        tag = ''.join(x.replace('.', '') for x in exts)
        path = os.path.join(ROOT, 'data', '_dianping2_bak_%s.json' % tag)
        json.dump(bak, open(path, 'w', encoding='utf-8'), ensure_ascii=False)
        print('原值备份', path)
    conn.close()
    json.dump(pend[:800], open(os.path.join(ROOT, 'tools', '_dianping2_pending.json'), 'w',
                               encoding='utf-8'), ensure_ascii=False, indent=1)
    print('\n=== %s 完成 %.1f 分钟 ===' % ('写库' if a.run else '试跑(未写库)', (time.time() - t0) / 60))
    print('卷 %d  试 %d 题  改 %d  校验不过 %d  新解析不够长 %d' % (
        stats['vol'], stats['try'], stats['ok'], stats['bad'], stats['short']))
    for qid, o, n in ex:
        print('  #%d 旧%d字→新%d字 | %s' % (qid, len(o), len(n), n.replace('\n', ' ')[:110]))


if __name__ == '__main__':
    main()

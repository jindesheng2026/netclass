# -*- coding: utf-8 -*-
u"""
P0B 批量：按历史配对候选（试卷 <-> 答案卷）逐对回填
用法：
  python tools\pair_batch.py --limit 100            试算前 100 对
  python tools\pair_batch.py --limit 100 --apply    写库
  python tools\pair_batch.py --all                  全部 3552 对
"""
import os, sys, sqlite3, re, csv, argparse, datetime
ROOT = r'E:\jin\netclass'
os.chdir(ROOT); sys.path.insert(0, ROOT)
sys.stdout.reconfigure(encoding='utf-8')
import textkit, parser
from pair_ans import segs, ans_map_multi, fingerprint, JUNK

DB = os.path.join(ROOT, 'data', 'app.db')
CSV_SRC = os.path.join(ROOT, 'data', 'export', '答案反查_配对候选.csv')


def load(rid, conn):
    r = conn.execute('SELECT * FROM resources WHERE id=?', (rid,)).fetchone()
    media = os.path.join(ROOT, 'data', 'media', str(rid))
    os.makedirs(media, exist_ok=True)
    lines, _ = textkit.extract_text_lines(r['path'], media, 'p%d' % rid)
    return r, lines


def run_pair(paper, key, conn, cache):
    try:
        if paper not in cache:
            cache[paper] = load(paper, conn)
        if key not in cache:
            cache[key] = load(key, conn)
    except Exception as e:
        return {'err': u'提取失败 %s' % str(e)[:30]}
    rp, lp = cache[paper]; rk, lk = cache[key]
    sp, sk = segs(lp), segs(lk)
    if len(sp) < 3 or len(sk) < 3:
        # 整卷模式：单套试卷 + 单套答案册，题号 1..N 直接对应
        am = {k: v for k, v in ans_map_multi(lk).items()
              if v and not (JUNK.search(v) and len(v) <= 6)}
        if len(am) < 10:
            return {'err': u'答案项太少 %d' % len(am)}
        qrows = conn.execute('SELECT id,seq,stem,answer FROM questions WHERE resource_id=?', (paper,)).fetchall()
        if not qrows:
            return {'err': u'库内无题'}
        mx = max([x['seq'] or 0 for x in qrows] + [0])
        if abs(mx - max(am)) > 8:
            return {'err': u'题号对不上 库%d 答%d' % (mx, max(am))}
        # 题干对应校验：答案卷自己也解析过题，同题号题干前 20 字应大量重合
        krows = conn.execute('SELECT seq,stem FROM questions WHERE resource_id=?', (key,)).fetchall()
        if len(krows) >= 10:
            km = {x['seq']: fingerprint(x['stem'])[:20] for x in krows}
            qm = {x['seq']: fingerprint(x['stem'])[:20] for x in qrows}
            same = sum(1 for s in qm if qm[s] and s in km and qm[s] == km[s])
            if same < max(5, len(qm) * 0.5):
                return {'err': u'题干不对应 %d/%d' % (same, len(qm))}
        fill = [(x['id'], am[x['seq']]) for x in qrows
                if x['seq'] in am and not (x['answer'] or u'').strip()]
        hit = sum(1 for x in qrows if (am.get(x['seq']) or u'').strip())
        return {'paper': paper, 'key': key, 'segs': 1, 'todo': hit,
                'fill': fill, 'conflict': 0, 'miss': len(qrows) - hit}
    cnt = {}
    ka = {}
    for t, a, b in sk:
        n = cnt.get(t, 0); cnt[t] = n + 1
        ka[(t, n)] = (a, b)
    cnt2, todo, nseg = {}, [], 0
    for t, a, b in sp:
        n = cnt2.get(t, 0); cnt2[t] = n + 1
        if (t, n) not in ka:
            continue
        aa, ab = ka[(t, n)]
        qs = parser.parse_lines(lp[a:b], subject=(rp['subject'] or ''), keep_num=True)
        if isinstance(qs, tuple):
            qs = qs[0]
        am = {k: v for k, v in ans_map_multi(lk[aa:ab]).items()
              if v and not (JUNK.search(v) and len(v) <= 6)}
        if not am:
            continue
        nseg += 1
        for q in qs:
            v = (am.get(q.get('seq')) or u'').strip()
            if v:
                fp = fingerprint(q.get('stem'))
                if len(fp) >= 12:
                    todo.append((fp, v))
    if nseg < 3:
        return {'err': u'配段不足 %d' % nseg}
    qrows = conn.execute('SELECT id,stem,answer FROM questions WHERE resource_id=?', (paper,)).fetchall()
    idx = {}
    for x in qrows:
        idx.setdefault(fingerprint(x['stem']), []).append(x)
    fill, conflict, miss = [], 0, 0
    for fp, v in todo:
        c = idx.get(fp) or []
        if len(c) != 1:
            miss += 1; continue
        old = (c[0]['answer'] or u'').strip()
        if old:
            if old != v and not JUNK.search(old):
                conflict += 1
            continue
        fill.append((c[0]['id'], v))
    return {'paper': paper, 'key': key, 'segs': nseg, 'todo': len(todo),
            'fill': fill, 'conflict': conflict, 'miss': miss}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--limit', type=int, default=100)
    ap.add_argument('--all', action='store_true')
    ap.add_argument('--apply', action='store_true')
    args = ap.parse_args()
    conn = sqlite3.connect(DB, timeout=90); conn.row_factory = sqlite3.Row
    pairs = []
    with open(CSV_SRC, encoding='utf-8-sig') as f:
        for row in csv.DictReader(f):
            try:
                pairs.append((int(row['std_rid']), int(row['ans_rid'])))
            except Exception:
                continue
    if not args.all:
        pairs = pairs[:args.limit]
    bak = None
    if args.apply:
        bak = '_p0b_bak_%s' % datetime.date.today().strftime('%Y%m%d')
        conn.execute('CREATE TABLE IF NOT EXISTS %s(qid INTEGER PRIMARY KEY, old_answer TEXT, new_answer TEXT, rid INTEGER, at TEXT)' % bak)
        conn.commit()
    cache, ok, tot, skips = {}, 0, 0, 0
    cur = conn.cursor()
    for paper, key in pairs:
        res = run_pair(paper, key, conn, cache)
        if 'err' in res:
            skips += 1
            if skips <= 8:
                print(u'  %d<-%d SKIP %s' % (paper, key, res['err']))
            continue
        if res['fill']:
            ok += 1; tot += len(res['fill'])
            print(u'  %d<-%d 配段%-2d 可填%-3d 冲突%d' % (paper, key, res['segs'], len(res['fill']), res['conflict']))
            if args.apply:
                for qid, v in res['fill']:
                    cur.execute('INSERT OR REPLACE INTO %s(qid,old_answer,new_answer,rid,at) VALUES(?,?,?,?,?)' % bak,
                                (qid, u'', v, paper, datetime.datetime.now().isoformat(timespec='seconds')))
                    cur.execute('UPDATE questions SET answer=?,has_answer=1 WHERE id=?', (v, qid))
                    cur.execute("INSERT INTO q_review_log(qid,rid,code,action,detail,uid,at) VALUES(?,?,?,?,?,?,?)",
                                (qid, paper, 'P0B', 'fill_ans', v[:60], 2, datetime.datetime.now().isoformat(timespec='seconds')))
        cache = {k: v for k, v in cache.items() if k in (paper, key)}
    if args.apply:
        conn.commit()
    print(u'\n共 %d 对：命中 %d 对，可回填 %d 条，跳过 %d 对%s' % (
        len(pairs), ok, tot, skips, (u'，已写库' if args.apply else u'（未写库）')))


if __name__ == '__main__':
    main()

# -*- coding: utf-8 -*-
u"""CM3P：A 类初中数学卷并行重解析 → 增量补题 + 补答案（8 进程解析，主进程串行写库）"""
import os, sys, sqlite3, re, json, argparse, datetime, time
ROOT = r'E:\jin\netclass'
DB = os.path.join(ROOT, 'data', 'app.db')
WM = re.compile(r'【IMG:([^】]+?)\.wmf】', re.I)


def norm_img(txt, imgs):
    if not txt:
        return u''
    if isinstance(txt, (list, tuple)):
        return json.dumps([norm_img(x, imgs) for x in txt], ensure_ascii=False)
    txt = str(txt)
    pngs = set(x.lower() for x in (imgs or []))

    def f(m):
        b = m.group(1)
        return u'【IMG:%s.png】' % b if (b.lower() + '.png') in pngs else m.group(0)
    return WM.sub(f, txt)


def work(chunk):
    os.chdir(ROOT); sys.path.insert(0, ROOT)
    import parser as P
    import textkit
    # 媒体图早已在 media_dir 里转好，跳过每卷起一个 PowerShell 转 wmf 的开销
    textkit.convert_wmf_to_png = lambda d: None
    c = sqlite3.connect('file:' + DB + '?mode=ro', uri=True, timeout=60)
    c.row_factory = sqlite3.Row
    out = []
    for rid in chunk:
        try:
            res = c.execute("SELECT * FROM resources WHERE id=?", (rid,)).fetchone()
            if not res:
                continue
            qs = P.parse_resource(dict(res))[1] or []
        except Exception:
            continue
        old = {r['seq']: (r['id'], r['has_answer'], r['answer']) for r in c.execute(
            "SELECT id,seq,has_answer,answer FROM questions WHERE resource_id=? AND pickable=1", (rid,))}
        fill, ins = [], []
        for q in qs:
            s = q.get('seq')
            if s is None:
                continue
            imgs = q.get('images') or []
            ans = (q.get('answer') or u'').strip()
            if s in old:
                qid, ha, _a = old[s]
                if (not ha) and ans and len(ans) <= 200:
                    fill.append([qid, ans[:400]])
                continue
            stem = norm_img(q.get('stem') or u'', imgs)
            if len(re.sub(r'\s+', '', stem)) < 8:
                continue
            ins.append([int(s), q.get('qtype') or 'choice', stem, norm_img(q.get('options') or u'', imgs),
                        ans[:400] if len(ans) <= 200 else u'', (q.get('analysis') or u'')[:600],
                        json.dumps(q.get('points') or [], ensure_ascii=False) if isinstance(q.get('points'), list) else (q.get('points') or u''),
                        q.get('score') or 0, json.dumps(imgs, ensure_ascii=False)])
        if fill or ins:
            out.append([rid, fill, ins])
    c.close()
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--limit', type=int, default=0)
    ap.add_argument('--apply', action='store_true')
    ap.add_argument('--workers', type=int, default=8)
    ap.add_argument('--chunk', type=int, default=5)
    ap.add_argument('--skip-done', action='store_true')
    a = ap.parse_args()
    c = sqlite3.connect(DB, timeout=120); c.row_factory = sqlite3.Row
    G = "r.subject='数学' AND r.grade IN ('七年级','八年级','九年级')"
    rids = [x[0] for x in c.execute("""SELECT DISTINCT q.resource_id FROM questions q JOIN resources r ON r.id=q.resource_id
        WHERE """ + G + """ AND q.pickable=1 AND q.has_answer=0 AND COALESCE(r.answer_count,0)>0 ORDER BY q.resource_id""")]
    done = set()
    if a.skip_done:
        try:
            rows = c.execute("SELECT DISTINCT rid FROM _cm3_bak_%s" % datetime.date.today().strftime('%Y%m%d')).fetchall()
            done = set(x[0] for x in rows)
        except Exception:
            pass
    rids = [r for r in rids if r not in done]
    if a.limit:
        rids = rids[:a.limit]
    print(u'待处理卷 %d，进程 %d%s' % (len(rids), a.workers, u'（写库）' if a.apply else u'（dry）'), flush=True)
    import multiprocessing as mp
    n = a.chunk
    chunks = [rids[i:i + n] for i in range(0, len(rids), n)]
    now = datetime.datetime.now().isoformat(timespec='seconds')
    bak = '_cm3_bak_%s' % datetime.date.today().strftime('%Y%m%d')
    if a.apply:
        c.execute('CREATE TABLE IF NOT EXISTS %s(qid INTEGER PRIMARY KEY, rid INT, payload TEXT, at TEXT)' % bak)
        c.commit()
    t0 = time.time(); nv = nins = nfill = 0
    with mp.Pool(a.workers) as pool:
        for k, res in enumerate(pool.imap_unordered(work, chunks), 1):
            for rid, fill, ins in res:
                if a.apply:
                    for qid, ans in fill:
                        c.execute("INSERT OR REPLACE INTO %s(qid,rid,payload,at) VALUES(?,?,?,?)" % bak,
                                  (qid, rid, json.dumps({'ans': ans}, ensure_ascii=False), now))
                        c.execute("UPDATE questions SET answer=?, has_answer=1 WHERE id=?", (ans, qid))
                        c.execute("INSERT INTO q_review_log(qid,rid,code,action,detail,uid,at) VALUES(?,?,?,?,?,?,?)",
                                  (qid, rid, 'CM3', 'ans_fill', ans[:60], 2, now))
                    for it in ins:
                        c.execute("""INSERT INTO questions(resource_id,seq,qtype,stem,options,answer,analysis,points,score,
                            images,has_answer,opts_bad,cond_bad,pickable,txt_bad,is_final)
                            VALUES(?,?,?,?,?,?,?,?,?,?,?,0,0,1,0,1)""",
                                  (rid, it[0], it[1], it[2], it[3], it[4], it[5], it[6], it[7], it[8],
                                   1 if it[4] else 0))
                nv += 1; nins += len(ins); nfill += len(fill)
                print(u' 分片%d/%d 卷%d 补题%d 补答案%d | 累计卷%d 题%d 答案%d | %.0fs' %
                      (k, len(chunks), rid, len(ins), len(fill), nv, nins, nfill, time.time() - t0), flush=True)
            if a.apply:
                c.commit()
    print(u'\n汇总：卷 %d，补题 %d，补答案 %d，用时 %.0f 分%s' %
          (nv, nins, nfill, (time.time() - t0) / 60, u'（已写库）' if a.apply else u'（dry）'), flush=True)


if __name__ == '__main__':
    main()

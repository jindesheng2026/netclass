# -*- coding: utf-8 -*-
u"""CM3：A 类卷按 seq 增量补题 + 补答案（重解析结果 vs 库内现状）"""
import os, sys, sqlite3, argparse, datetime, re, json
ROOT = r'E:\jin\netclass'
os.chdir(ROOT); sys.path.insert(0, ROOT)
sys.stdout.reconfigure(encoding='utf-8')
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
        base = m.group(1)
        return u'【IMG:%s.png】' % base if (base.lower() + '.png') in pngs else m.group(0)
    return WM.sub(f, txt)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--limit', type=int, default=0)
    ap.add_argument('--apply', action='store_true')
    ap.add_argument('--rids', default='')
    a = ap.parse_args()
    import parser as P
    c = sqlite3.connect(DB, timeout=120); c.row_factory = sqlite3.Row
    G = "r.subject='数学' AND r.grade IN ('七年级','八年级','九年级')"
    if a.rids:
        rids = [int(x) for x in a.rids.split(',') if x.strip()]
    else:
        rids = [x[0] for x in c.execute("""SELECT DISTINCT q.resource_id FROM questions q JOIN resources r ON r.id=q.resource_id
            WHERE """ + G + """ AND q.pickable=1 AND q.has_answer=0 AND COALESCE(r.answer_count,0)>0 ORDER BY q.resource_id""")]
    if a.limit:
        rids = rids[:a.limit]
    print(u'待处理卷 %d' % len(rids))
    now = datetime.datetime.now().isoformat(timespec='seconds')
    bak = '_cm3_bak_%s' % datetime.date.today().strftime('%Y%m%d')
    if a.apply:
        c.execute('CREATE TABLE IF NOT EXISTS %s(qid INTEGER PRIMARY KEY, rid INT, payload TEXT, at TEXT)' % bak)
    nins = nfill = nv = nfail = 0
    for i, rid in enumerate(rids, 1):
        res = c.execute("SELECT * FROM resources WHERE id=?", (rid,)).fetchone()
        if not res:
            continue
        try:
            qs = P.parse_resource(dict(res))[1] or []
        except Exception:
            nfail += 1
            continue
        old = {r['seq']: r for r in c.execute(
            "SELECT id,seq,stem,answer,has_answer,options,qtype FROM questions WHERE resource_id=? AND pickable=1", (rid,))}
        ins = fill = 0
        for q in qs:
            s = q.get('seq')
            if s is None:
                continue
            imgs = q.get('images') or []
            stem = norm_img(q.get('stem') or u'', imgs)
            ans = (q.get('answer') or u'').strip()
            opts = norm_img(q.get('options') or u'', imgs)
            if s in old:
                t = old[s]
                if (not t['has_answer']) and ans and len(ans) <= 200:
                    fill += 1
                    if a.apply:
                        c.execute("INSERT OR REPLACE INTO %s(qid,rid,payload,at) VALUES(?,?,?,?)" % bak,
                                  (t['id'], rid, json.dumps({'old_answer': t['answer']}, ensure_ascii=False), now))
                        c.execute("UPDATE questions SET answer=?, has_answer=1 WHERE id=?", (ans[:400], t['id']))
                        c.execute("INSERT INTO q_review_log(qid,rid,code,action,detail,uid,at) VALUES(?,?,?,?,?,?,?)",
                                  (t['id'], rid, 'CM3', 'ans_fill', ans[:60], 2, now))
                continue
            # 新 seq：补题
            if len(re.sub(r'\s+', '', stem)) < 8:
                continue
            ins += 1
            if a.apply:
                mx = c.execute("SELECT COALESCE(MAX(id),0) FROM questions").fetchone()[0]
                pass
                c.execute("""INSERT INTO questions(resource_id,seq,qtype,stem,options,answer,analysis,points,score,
                    images,has_answer,opts_bad,cond_bad,pickable,txt_bad,is_final)
                    VALUES(?,?,?,?,?,?,?,?,?,?,?,0,0,1,0,1)""",
                          (rid, int(s), q.get('qtype') or 'choice', stem, opts,
                           ans if len(ans) <= 200 else u'', (q.get('analysis') or u'')[:600],
                           u','.join(q.get('points') or []) if isinstance(q.get('points'), list) else (q.get('points') or u''),
                           q.get('score') or 0, json.dumps(imgs, ensure_ascii=False), 1 if ans else 0))
                nq = c.execute("SELECT last_insert_rowid()").fetchone()[0]
                c.execute("INSERT INTO q_review_log(qid,rid,code,action,detail,uid,at) VALUES(?,?,?,?,?,?,?)",
                          (nq, rid, 'CM3', 'q_add', stem[:40], 2, now))
        if ins or fill:
            nv += 1; nins += ins; nfill += fill
            print(u'[%d/%d] 卷%d 新解析 %d，补题 %d，补答案 %d' % (i, len(rids), rid, len(qs), ins, fill))
        if a.apply:
            c.commit()
    print(u'\n汇总：卷 %d，补题 %d，补答案 %d，异常 %d 卷%s' % (nv, nins, nfill, nfail, u'（已写库）' if a.apply else u'（dry）'))


if __name__ == '__main__':
    main()

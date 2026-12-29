# -*- coding: utf-8 -*-
u"""P1-OPT：题干内嵌选项的题，按「原卷重解析」切出 options 后原位回填（不动题号、不整卷替换）"""
import os, sys, sqlite3, json, argparse, datetime, re
ROOT = r'E:\jin\netclass'
os.chdir(ROOT); sys.path.insert(0, ROOT)
sys.stdout.reconfigure(encoding='utf-8')
DB = os.path.join(ROOT, 'data', 'app.db')

BAD = ("pickable=1 AND (options IS NULL OR options IN ('','[]')) AND answer IN ('A','B','C','D') "
       "AND stem LIKE '%A．%' AND stem LIKE '%B．%' AND stem LIKE '%C．%'")


def key(st):
    return re.sub(r'\s+', '', (st or u''))[:25]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--limit', type=int, default=0)
    ap.add_argument('--apply', action='store_true')
    ap.add_argument('--rids', default='')
    a = ap.parse_args()
    import parser as P
    conn = sqlite3.connect(DB, timeout=90); conn.row_factory = sqlite3.Row
    if a.rids:
        rids = [int(x) for x in a.rids.split(',') if x.strip()]
    else:
        rids = [r[0] for r in conn.execute("SELECT DISTINCT resource_id FROM questions WHERE " + BAD + " ORDER BY resource_id")]
    if a.limit:
        rids = rids[:a.limit]
    print(u'待处理卷 %d' % len(rids))
    bak = None
    if a.apply:
        bak = '_p1opt_bak_%s' % datetime.date.today().strftime('%Y%m%d')
        conn.execute('CREATE TABLE IF NOT EXISTS %s(qid INTEGER PRIMARY KEY, rid INT, old_options TEXT, old_stem TEXT, old_qtype TEXT, at TEXT)' % bak)
    nupd = nvol = nfail = 0
    for i, rid in enumerate(rids, 1):
        res = conn.execute("SELECT * FROM resources WHERE id=?", (rid,)).fetchone()
        if not res:
            continue
        try:
            out = P.parse_resource(dict(res))
            st, qs = out[0], out[1]
        except Exception as e:
            nfail += 1
            print(u'[%d/%d] 卷%d 解析异常 %s' % (i, len(rids), rid, e))
            continue
        if not qs:
            continue
        old = conn.execute("SELECT id,seq,stem,options,answer FROM questions WHERE resource_id=? AND pickable=1", (rid,)).fetchall()
        okeys = {}
        for r in old:
            okeys[(r['seq'], key(r['stem']))] = r
            okeys[('K', key(r['stem']))] = r
        cnt = 0
        for q in qs:
            if not q.get('options') or len(q['options']) < 3:
                continue
            ans = (q.get('answer') or u'').strip().upper()[:1]
            if ans not in 'ABCD':
                continue
            tgt = okeys.get((q.get('seq'), key(q.get('stem')))) or okeys.get(('K', key(q.get('stem'))))
            if not tgt:
                continue
            if (tgt['options'] or u'') not in (u'', u'[]'):
                continue
            if (tgt['answer'] or u'').strip().upper()[:1] != ans:
                continue
            cnt += 1
            if a.apply:
                conn.execute("INSERT OR REPLACE INTO %s(qid,rid,old_options,old_stem,old_qtype,at) VALUES(?,?,?,?,?,?)" % bak,
                             (tgt['id'], rid, tgt['options'] or u'', tgt['stem'] or u'', u'',
                              datetime.datetime.now().isoformat(timespec='seconds')))
                conn.execute("UPDATE questions SET options=?, qtype=?, stem=? WHERE id=?",
                             (json.dumps(q['options'], ensure_ascii=False), u'choice', q.get('stem') or '', tgt['id']))
                conn.execute("INSERT INTO q_review_log(qid,rid,code,action,detail,uid,at) VALUES(?,?,?,?,?,?,?)",
                             (tgt['id'], rid, 'P1OPT', 'fill_options', u'%d项' % len(q['options']), 2,
                              datetime.datetime.now().isoformat(timespec='seconds')))
        if cnt:
            nvol += 1; nupd += cnt
        if a.apply:
            conn.commit()
        if i % 20 == 0 or cnt:
            print(u'[%d/%d] 卷%d %s 命中%d 累计 卷%d/%d题' % (i, len(rids), rid, st, cnt, nvol, nupd))
    print(u'\n汇总：卷 %d，可回填 %d 条，异常 %d 卷%s' % (nvol, nupd, nfail, u'，已写库' if a.apply else u'（dry）'))


if __name__ == '__main__':
    main()

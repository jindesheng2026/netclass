# -*- coding: utf-8 -*-
u"""CM2：A 类卷（卷里有答案但题缺答案）重解析后按题干匹配回填答案，不整卷替换"""
import os, sys, sqlite3, argparse, datetime, re
ROOT = r'E:\jin\netclass'
os.chdir(ROOT); sys.path.insert(0, ROOT)
sys.stdout.reconfigure(encoding='utf-8')
DB = os.path.join(ROOT, 'data', 'app.db')


def k(st):
    return re.sub(r'\s+', u'', (st or u''))[:25]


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
            WHERE """ + G + """ AND q.pickable=1 AND q.has_answer=0 AND COALESCE(r.answer_count,0)>0
            ORDER BY q.resource_id""")]
    if a.limit:
        rids = rids[:a.limit]
    print(u'待处理卷 %d' % len(rids))
    bak = None
    now = datetime.datetime.now().isoformat(timespec='seconds')
    if a.apply:
        bak = '_cm2_bak_%s' % datetime.date.today().strftime('%Y%m%d')
        c.execute('CREATE TABLE IF NOT EXISTS %s(qid INTEGER PRIMARY KEY, rid INT, old_answer TEXT, at TEXT)' % bak)
    nv = nq = nfail = 0
    for i, rid in enumerate(rids, 1):
        res = c.execute("SELECT * FROM resources WHERE id=?", (rid,)).fetchone()
        if not res:
            continue
        try:
            out = P.parse_resource(dict(res))
            qs = out[1] or []
        except Exception:
            nfail += 1
            continue
        old = c.execute("SELECT id,seq,stem,answer,has_answer FROM questions WHERE resource_id=? AND pickable=1", (rid,)).fetchall()
        m = {}
        by_seq = {}
        for r in old:
            m.setdefault(k(r['stem']), []).append(r)
            by_seq[r['seq']] = r
        cnt = 0
        for q in qs:
            av = (q.get('answer') or u'').strip()
            if not av or len(av) > 200:
                continue
            qk = k(q.get('stem'))
            cand = m.get(qk) or []
            if len(cand) != 1:
                # 退回按题号匹配，要求题干前 12 字一致
                t2 = by_seq.get(q.get('seq'))
                cand = [t2] if (t2 and k(t2['stem'])[:12] == qk[:12]) else []
            if len(cand) != 1 and len(qs) == len(old):
                # 整卷题数一致时，题干被选项污染导致匹配失败也认题号
                t3 = by_seq.get(q.get('seq'))
                cand = [t3] if t3 else []
            if len(cand) != 1:
                continue
            t = cand[0]
            if t['has_answer']:
                continue
            cnt += 1
            if a.apply:
                c.execute("INSERT OR REPLACE INTO %s(qid,rid,old_answer,at) VALUES(?,?,?,?)" % bak, (t['id'], rid, t['answer'] or u'', now))
                c.execute("UPDATE questions SET answer=?, has_answer=1 WHERE id=?", (av[:400], t['id']))
                c.execute("INSERT INTO q_review_log(qid,rid,code,action,detail,uid,at) VALUES(?,?,?,?,?,?,?)",
                          (t['id'], rid, 'CM2', 'ans_fill', av[:60], 2, now))
        if cnt:
            nv += 1; nq += cnt
        if a.apply:
            c.commit()
        if cnt or i % 50 == 0:
            print(u'[%d/%d] 卷%d 新解析 %d 题 / %d 答，回填 %d' % (i, len(rids), rid, len(qs), sum(1 for q in qs if q.get('answer')), cnt))
    print(u'\n汇总：卷 %d，可回填 %d 条，异常 %d 卷%s' % (nv, nq, nfail, u'（已写库）' if a.apply else u'（dry）'))


if __name__ == '__main__':
    main()

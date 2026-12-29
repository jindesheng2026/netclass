# -*- coding: utf-8 -*-
u"""第4项：failed 卷 / 空卷 重试解析入库"""
import os, sys, sqlite3, json, argparse, datetime
ROOT = r'E:\jin\netclass'
os.chdir(ROOT); sys.path.insert(0, ROOT)
sys.stdout.reconfigure(encoding='utf-8')
ap = argparse.ArgumentParser()
ap.add_argument('--kind', default='failed', choices=['failed', 'empty'])
ap.add_argument('--apply', action='store_true')
ap.add_argument('--limit', type=int, default=0)
ap.add_argument('--shard', default='', help=u'k/n 分片')
a = ap.parse_args()
import parser as P
c = sqlite3.connect(os.path.join(ROOT, 'data', 'app.db'), timeout=300)
c.row_factory = sqlite3.Row
if a.kind == 'failed':
    rids = [r[0] for r in c.execute("SELECT id FROM resources WHERE parse_status='failed'")]
else:
    rids = [r[0] for r in c.execute(
        "SELECT id FROM resources WHERE question_count=0 AND parse_status!='failed'")]
if a.limit:
    rids = rids[:a.limit]
if a.shard:
    k, n = [int(x) for x in a.shard.split('/')]
    rids = rids[k::n]
print(u'待重试 %s 卷 %d' % (a.kind, len(rids)))
now = datetime.datetime.now().isoformat(timespec='seconds')
bak = '_retry_bak_20261212'
c.execute('CREATE TABLE IF NOT EXISTS %s(qid INTEGER PRIMARY KEY, rid INT, payload TEXT, at TEXT)' % bak)
okv = 0; nq = 0
for i, rid in enumerate(rids, 1):
    r = c.execute("SELECT * FROM resources WHERE id=?", (rid,)).fetchone()
    if not r:
        continue
    try:
        qs = P.parse_resource(dict(r))[1] or []
    except Exception as e:
        continue
    if not qs:
        continue
    okv += 1; nq += len(qs)
    print(u'[%d/%d] 卷%d 解析出 %d 题' % (i, len(rids), rid, len(qs)), flush=True)
    if not a.apply:
        continue
    for old in c.execute("SELECT * FROM questions WHERE resource_id=?", (rid,)):
        c.execute('INSERT OR REPLACE INTO %s(qid,rid,payload,at) VALUES(?,?,?,?)' % bak,
                  (old['id'], rid, json.dumps(dict(old), ensure_ascii=False), now))
    c.execute("DELETE FROM questions WHERE resource_id=?", (rid,))
    for q in qs:
        imgs = q.get('images') or []
        ans = (q.get('answer') or u'')
        opts = q.get('options') or u''
        if isinstance(opts, (list, tuple)):
            opts = json.dumps(opts, ensure_ascii=False)
        pts = q.get('points')
        if isinstance(pts, list):
            pts = json.dumps(pts, ensure_ascii=False)
        c.execute("""INSERT INTO questions(resource_id,seq,qtype,stem,options,answer,analysis,points,score,
            images,has_answer,opts_bad,cond_bad,pickable,txt_bad,is_final)
            VALUES(?,?,?,?,?,?,?,?,?,?,?,0,0,1,0,1)""",
                  (rid, q.get('seq'), q.get('qtype') or 'choice', (q.get('stem') or u''),
                   opts, ans[:400] if ans else u'',
                   (q.get('analysis') or u'')[:600], pts or u'',
                   q.get('score') or 0, json.dumps(imgs, ensure_ascii=False), 1 if ans else 0))
    c.execute("""UPDATE resources SET question_count=(SELECT count(*) FROM questions WHERE resource_id=?),
        answer_count=(SELECT count(*) FROM questions WHERE resource_id=? AND has_answer=1),
        parse_status='ok' WHERE id=?""", (rid, rid, rid))
    c.commit()
print(u'\n可出题卷 %d / %d，题 %d%s' % (okv, len(rids), nq, u'（已写库）' if a.apply else u'（dry）'))
if a.apply:
    print(u'全库在池:', c.execute("SELECT COUNT(*) FROM questions WHERE pickable=1").fetchone()[0])

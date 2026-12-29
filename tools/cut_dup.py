# -*- coding: utf-8 -*-
u"""切碎型重复条出池：题干以「A、」开头、选项第一项是题干后半（以 B/C 开头且够长），
   且同卷里已有一条题干前缀相同的正常题 —— 这条就是被切碎的重复件，出池。
   预演不加 --go。
"""
import os, sys, sqlite3, json, datetime, re
ROOT = r'E:\jin\netclass'
sys.path.insert(0, ROOT)
os.chdir(ROOT)
sys.stdout.reconfigure(encoding='utf-8')
DB = os.path.join(ROOT, 'data', 'app.db')
BAK = '_r14_bak_20261211'
GO = '--go' in sys.argv
c = sqlite3.connect(DB, timeout=120)
c.row_factory = sqlite3.Row


def key15(s):
    return re.sub(u'[\\s，,。、：:．.\\-—_/／（）()]', '', (s or ''))[:10]


rows = c.execute("SELECT id,resource_id,seq,stem,options FROM questions WHERE pickable=1 "
                 "AND substr(replace(stem,' ',''),1,2)='A、'").fetchall()
by_paper = {}
for q in c.execute("SELECT id,resource_id,seq,stem,options FROM questions WHERE pickable=1").fetchall():
    by_paper.setdefault(q['resource_id'], []).append(q)

kill = []
for r in rows:
    o = json.loads(r['options'] or '[]') if r['options'] else []
    if not isinstance(o, list) or not o:
        continue
    o0 = str(o[0]).replace(' ', '')
    if o0[:1] not in (u'B', u'C') or len(o0) <= 6:
        continue
    k = key15(r['stem'])
    for s in by_paper.get(r['resource_id'], []):
        if s['id'] == r['id']:
            continue
        if key15(s['stem']) == k and len((s['stem'] or '')) > len(r['stem'] or ''):
            kill.append((r['id'], r['resource_id'], r['seq'], (r['stem'] or '')[:34], s['id'], s['seq']))
            break
print(u'切碎重复条 %d 条（涉及 %d 卷）' % (len(kill), len(set(x[1] for x in kill))))
for x in kill:
    print(u'   #%s 卷%s seq=%s | %s | 正常姐妹 #%s seq=%s' % x)
if not GO:
    print(u'预演，未写库')
    raise SystemExit
c.execute('CREATE TABLE IF NOT EXISTS %s AS SELECT * FROM questions WHERE 0' % BAK)
n = 0
for x in kill:
    c.execute('INSERT OR IGNORE INTO %s SELECT * FROM questions WHERE id=?' % BAK, (x[0],))
    n += c.execute('UPDATE questions SET pickable=0 WHERE id=? AND pickable=1', (x[0],)).rowcount
    c.execute("INSERT INTO q_review_log(qid,rid,code,action,detail,uid,at) VALUES(?,?,?,?,?,?,?)",
              (x[0], x[1], 'R14', 'dedup', u'「A、B 被切成选项」的重复条，同卷已有完整题', 2,
               datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')))
c.commit()
print(u'已出池 %d 条，备份 %s' % (n, BAK))

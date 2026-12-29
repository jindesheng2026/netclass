# -*- coding: utf-8 -*-
u"""短题干第一层：真碎片出池 + 判断题 qtype 校正"""
import sqlite3, sys, re, json, argparse, datetime, collections
sys.stdout.reconfigure(encoding='utf-8')
ap = argparse.ArgumentParser()
ap.add_argument('--apply', action='store_true')
a = ap.parse_args()
c = sqlite3.connect(r'data\app.db', timeout=300)
c.row_factory = sqlite3.Row
IMG = re.compile(u'【(?:IMG|FIG):[^】]+】')
CJK = re.compile(u'[\\u4e00-\\u9fff]')
JUDGE = re.compile(u'（）|\\(\\)|（\\s*）')
CMD = re.compile(u'计算|口算|求|化简|解方程|比较|判断|连一连|看图|填')
ANS_J = re.compile(u'^(?:对|错|√|×|正确|错误|是|否)\\s*$')

rows = c.execute("""SELECT q.id,q.qtype,q.stem,q.options,q.answer FROM questions q
  JOIN resources r ON r.id=q.resource_id WHERE q.pickable=1 AND r.subject='数学'""").fetchall()
frag = []
judge = []
for r in rows:
    s = r['stem'] or u''
    body = IMG.sub(u'', s)
    if len(re.sub(r'\s+', '', body)) >= 10:
        continue
    has_img = bool(IMG.search(s))
    has_opt = bool(r['options'] and r['options'] not in ('[]', u''))
    if len(CJK.findall(body)) >= 2 or JUDGE.search(body) or CMD.search(body) or has_img or has_opt:
        # 判断题校正
        if JUDGE.search(body) and r['qtype'] != 'judge' and ANS_J.match((r['answer'] or u'').strip()):
            judge.append(r)
        continue
    frag.append(r)
print(u'真碎片 %d 条，待校正判断题 %d 条' % (len(frag), len(judge)))
for r in frag[:6]:
    print(u'  [碎片] #%d %r' % (r['id'], (r['stem'] or u'')[:50]))
for r in judge[:4]:
    print(u'  [判断] #%d qtype=%s ans=%r stem=%r' % (r['id'], r['qtype'], r['answer'], (r['stem'] or u'')[:40]))
if not a.apply:
    print(u'（dry run）')
    sys.exit(0)
now = datetime.datetime.now().isoformat(timespec='seconds')
bak = '_short_bak_20261212'
c.execute('CREATE TABLE IF NOT EXISTS %s(qid INTEGER PRIMARY KEY, kind TEXT, payload TEXT, at TEXT)' % bak)
for r in frag:
    c.execute('INSERT OR REPLACE INTO %s(qid,kind,payload,at) VALUES(?,?,?,?)' % bak,
              (r['id'], 'frag', json.dumps(dict(r), ensure_ascii=False), now))
    c.execute('UPDATE questions SET pickable=0 WHERE id=?', (r['id'],))
for r in judge:
    c.execute('INSERT OR REPLACE INTO %s(qid,kind,payload,at) VALUES(?,?,?,?)' % bak,
              (r['id'], 'judge', json.dumps(dict(r), ensure_ascii=False), now))
    c.execute("UPDATE questions SET qtype='judge' WHERE id=?", (r['id'],))
c.commit()
print(u'已处理：出池 %d，改 judge %d' % (len(frag), len(judge)))
print(u'全库在池:', c.execute("SELECT COUNT(*) FROM questions WHERE pickable=1").fetchone()[0])

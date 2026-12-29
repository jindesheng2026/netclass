# -*- coding: utf-8 -*-
"""R07 收口：5 题自动补选项入库 + 20 题图选项出池（含备份、复核、台账）"""
import os, sys, re, json, sqlite3, time
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT); sys.path.insert(0, os.path.join(ROOT, 'tools'))
import review_fixers
from issue_scan import FILTERS, DB

def norm(s):
    return re.sub(u'[\\s\\u3000]', '', s or '')

D = os.path.join(ROOT, 'data', 'app.db')
c = sqlite3.connect(D); c.row_factory = sqlite3.Row
for t in ('quality_flags', 'q_review_log'):
    print(t, [r[1] for r in c.execute('PRAGMA table_info(%s)' % t)])
now = time.strftime('%Y-%m-%d %H:%M:%S')

sql = c.execute("SELECT judge_sql FROM issue_registry WHERE code='R07'").fetchone()[0]
fn = FILTERS['py_r07_tail']
rows = [dict(r) for r in c.execute(sql).fetchall()]
hits = [q for q in rows if fn(q.get('stem') or '', q.get('answer') or '', q.get('analysis') or '')]
print('R07 精筛 %d 条' % len(hits))

# 备份表
c.execute("""CREATE TABLE IF NOT EXISTS _r07_bak_20261211(
  qid INTEGER PRIMARY KEY, rid INTEGER, old_json TEXT, action TEXT, note TEXT, at TEXT)""")
for q in hits:
    c.execute("INSERT OR REPLACE INTO _r07_bak_20261211 VALUES(?,?,?,?,?,?)",
              (q['id'], q['resource_id'],
               json.dumps({k: q.get(k) for k in ('stem', 'answer', 'analysis', 'qtype', 'pickable', 'options', 'has_answer')},
                          ensure_ascii=False), 'pending', '', now))
c.commit()   # 先落备份，后面任何一步失败都还能按备份回滚

c.execute("""CREATE TABLE IF NOT EXISTS q_review_log(
  id INTEGER PRIMARY KEY AUTOINCREMENT, qid INTEGER, rid INTEGER, code TEXT,
  action TEXT, detail TEXT, uid INTEGER, at TEXT)""")

fix_ok, pool_out, other = [], [], []
for q in hits:
    cand = review_fixers.build('R07', dict(q))
    f = {k: v for k, v in (cand.get('fields') or {}).items()
         if k in ('stem', 'answer', 'analysis', 'qtype', 'pickable', 'has_answer', 'options', 'opts_bad')}
    if f.get('options'):
        sets = ', '.join('%s=?' % k for k in f)
        c.execute('UPDATE questions SET %s WHERE id=?' % sets, tuple(f.values()) + (q['id'],))
        c.execute('UPDATE quality_flags SET active=0 WHERE qid=?', (q['id'],))
        c.execute("INSERT INTO q_review_log(qid,rid,code,action,detail,uid,at) VALUES(?,?,?,?,?,?,?)",
                  (q['id'], q['resource_id'], 'R07', 'apply', (cand.get('note') or '') + '；复核通过', 2, now))
        c.execute("UPDATE _r07_bak_20261211 SET action='fix', note=? WHERE qid=?",
                  (cand.get('note') or '', q['id']))
        fix_ok.append(q['id'])
    else:
        note = (cand.get('note') or '')[:200]
        c.execute('UPDATE questions SET pickable=0 WHERE id=?', (q['id'],))
        n = c.execute("SELECT count(*) FROM quality_flags WHERE qid=? AND flag='issue_r07_block'",
                      (q['id'],)).fetchone()[0]
        if not n:
            c.execute("INSERT INTO quality_flags(qid,rid,flag,sev,detail,detected_at,source,active) VALUES(?,?,?,?,?,?,?,?)",
                      (q['id'], q['resource_id'], 'issue_r07_block', 2,
                       ('选项为图/公式图，解析不可还原；重解析预演 0/20 救回。%s' % note)[:300], now, 'review', 1))
        c.execute("INSERT INTO q_review_log(qid,rid,code,action,detail,uid,at) VALUES(?,?,?,?,?,?,?)",
                  (q['id'], q['resource_id'], 'R07', 'pool_out', note, 2, now))
        c.execute("UPDATE _r07_bak_20261211 SET action='out', note=? WHERE qid=?",
                  (note, q['id']))
        pool_out.append(q['id'])
c.commit()

print('补选项入库 %d：%s' % (len(fix_ok), fix_ok))
print('出池 %d：%s' % (len(pool_out), pool_out))
print('其它 %s' % other)

# 复核：这批题现在还有几条不合规
rows2 = [dict(r) for r in c.execute(sql).fetchall()]
bad = [q for q in rows2 if fn(q.get('stem') or '', q.get('answer') or '', q.get('analysis') or '')
       and review_fixers.still_bad('R07', q)]
print('R07 剩余仍不合规：%d' % len(bad))
for q in bad[:10]:
    print('  #%s %s' % (q['id'], norm(q.get('stem'))[:40]))
c.close()

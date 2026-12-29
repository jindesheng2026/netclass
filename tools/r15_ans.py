# -*- coding: utf-8 -*-
u"""R15 答案非法组合：不盲改，分两档
 档A（非法：BB/AA/CC/DD 或多字母超出 A-D）→ 判为答案表错位，出池 + 清单待核
 档B（合法多选 AB/ACD 等）→ 只打 sev=2 标记，不判分不分池，等人工确认是否改判 multi
用法：--go 写库
"""
import sqlite3, re, sys, datetime, csv, os
sys.stdout.reconfigure(encoding='utf-8')
ROOT = r'E:\jin\netclass'
c = sqlite3.connect(os.path.join(ROOT, 'data', 'app.db'), timeout=60)
c.row_factory = sqlite3.Row
DRY = '--go' not in sys.argv

rows = c.execute("SELECT id,resource_id,seq,qtype,answer,stem,options FROM questions WHERE pickable=1 AND qtype='choice' "
                 "AND has_answer=1 AND UPPER(TRIM(answer)) NOT IN ('A','B','C','D')").fetchall()
A, B = [], []
for r in rows:
    a = (r['answer'] or u'').strip().upper()
    if re.fullmatch(u'[A-D]{2,4}', a) and len(set(a)) == len(a):
        B.append(r)
    else:
        A.append(r)

print(u'档A 非法组合（出池待核）%d 条 / %d 卷' % (len(A), len({r['resource_id'] for r in A})))
print(u'档B 合法多选（仅标记）  %d 条 / %d 卷' % (len(B), len({r['resource_id'] for r in B})))
if DRY:
    for r in A[:8]:
        print(u'  A #%s rid=%s ans=%r' % (r['id'], r['resource_id'], r['answer']))
    print(u'\n[dry-run]')
    sys.exit(0)

BAK = '_r15_bak_20261211'
c.execute('CREATE TABLE IF NOT EXISTS %s AS SELECT * FROM questions WHERE 0' % BAK)
c.execute("""CREATE TABLE IF NOT EXISTS quality_flags(
    qid INTEGER, rid INTEGER, flag TEXT, sev INTEGER, detail TEXT,
    detected_at TEXT, source TEXT, active INTEGER DEFAULT 1, PRIMARY KEY(qid, flag))""")
now = datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')
for r in A:
    c.execute('INSERT OR IGNORE INTO %s SELECT * FROM questions WHERE id=?' % BAK, (r['id'],))
    c.execute('UPDATE questions SET pickable=0 WHERE id=?', (r['id'],))
    c.execute("INSERT INTO quality_flags(qid,rid,flag,sev,detail,detected_at,source) VALUES(?,?,?,?,?,?,?) "
              "ON CONFLICT(qid,flag) DO UPDATE SET sev=excluded.sev,detected_at=excluded.detected_at,active=1",
              (r['id'], r['resource_id'], 'issue_r15_ans', 1, u'答案 %s 非法，疑答案表错位' % r['answer'], now, 'r15'))
    c.execute("INSERT INTO q_review_log(qid,rid,code,action,detail,uid,at) VALUES(?,?,?,?,?,?,?)",
              (r['id'], r['resource_id'], 'R15', 'out', u'答案 %s 非法出池' % r['answer'], 2, now))
for r in B:
    c.execute("INSERT INTO quality_flags(qid,rid,flag,sev,detail,detected_at,source) VALUES(?,?,?,?,?,?,?) "
              "ON CONFLICT(qid,flag) DO UPDATE SET sev=excluded.sev,detected_at=excluded.detected_at,active=1",
              (r['id'], r['resource_id'], 'issue_r15_multians', 2, u'答案 %s 为多选组合，待确认是否改判 multi' % r['answer'], now, 'r15'))
c.commit()

out = os.path.join(ROOT, 'data', 'export', 'R15_答案非法组合清单_20261211.csv')
with open(out, 'w', newline='', encoding='utf-8-sig') as f:
    w = csv.writer(f)
    w.writerow([u'档', u'题id', u'卷id', u'seq', u'答案', u'题干摘要'])
    for tag, lst in ((u'A出池', A), (u'B待核', B)):
        for r in lst:
            w.writerow([tag, r['id'], r['resource_id'], r['seq'], r['answer'],
                        (r['stem'] or u'').replace(u'\n', u' / ')[:120]])
print(u'\n已写库：出池 %d、标记 %d；清单 %s' % (len(A), len(B), out))

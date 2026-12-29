# -*- coding: utf-8 -*-
"""cm3_ans2 回填后的自检清理：把不合格的答案撤回（answer=NULL, has_answer=0），再同步卷级计数"""
import os, sys, re, json, sqlite3, datetime
sys.path.insert(0, r'E:\jin\netclass'); sys.path.insert(0, r'E:\jin\netclass\tools')
import importlib.util
spec = importlib.util.spec_from_file_location('a2', r'E:\jin\netclass\tools\cm3_ans2.py')
a2 = importlib.util.module_from_spec(spec); spec.loader.exec_module(a2)

DB = r'E:\jin\netclass\data\app.db'
BAK = '_cm3ans2_bak_20261212'
APPLY = '--apply' in sys.argv

con = sqlite3.connect(DB, timeout=180)
con.row_factory = sqlite3.Row
rows = con.execute("""SELECT b.qid, b.rid, b.payload, q.qtype, q.answer
                      FROM %s b JOIN questions q ON q.id=b.qid""" % BAK).fetchall()
bad = []
for r in rows:
    if not a2.confident(r['answer'], r['qtype']):
        bad.append((r['qid'], r['rid'], r['answer']))
print(u'备份 %d 条，不合格 %d 条' % (len(rows), len(bad)))
cnt = {}
for qid, rid, ans in bad:
    k = 'img' if (ans or '').lstrip().startswith('【IMG:') else ('page' if '页' in (ans or '') else 'other')
    cnt[k] = cnt.get(k, 0) + 1
print(u'类型分布', cnt)

if not APPLY:
    for x in bad[:12]:
        print('  撤:', x[2][:40])
    print(u'（dry-run，未写库；加 --apply 执行）')
    sys.exit(0)

now = datetime.datetime.now().isoformat(timespec='seconds')
rids = set()
for qid, rid, ans in bad:
    con.execute('UPDATE questions SET answer=NULL, has_answer=0 WHERE id=?', (qid,))
    con.execute('INSERT INTO q_review_log(qid,rid,code,action,detail,uid,at) VALUES(?,?,?,?,?,?,?)',
                (qid, rid, 'CM3ANS2', 'ans_rollback', (ans or '')[:60], 2, now))
    con.execute('DELETE FROM %s WHERE qid=?' % BAK, (qid,))
    rids.add(rid)
con.commit()

# 同步受影响卷的计数
n = 0
for rid in rids:
    qc, ac = con.execute('SELECT COUNT(*), SUM(has_answer) FROM questions WHERE resource_id=?', (rid,)).fetchone()
    con.execute('UPDATE resources SET question_count=?, answer_count=? WHERE id=?', (qc or 0, ac or 0, rid))
    n += 1
con.commit()
print(u'已撤回 %d 条，同步 %d 卷计数' % (len(bad), n))
con.close()
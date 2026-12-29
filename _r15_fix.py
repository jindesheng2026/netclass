# -*- coding: utf-8 -*-
u"""R15 收口：multi 题里答案被写成解析/整题文本的，从文本里取回选项字母"""
import sqlite3, sys, re, json, argparse, datetime
sys.stdout.reconfigure(encoding='utf-8')
ap = argparse.ArgumentParser()
ap.add_argument('--apply', action='store_true')
a = ap.parse_args()
c = sqlite3.connect(r'data\app.db'); c.row_factory = sqlite3.Row
PATS = [re.compile(u'【\\s*答案\\s*】\\s*([A-H]{1,4})'),
        re.compile(u'答案[\\s:：]+([A-H]{1,4})'),
        re.compile(u'选\\s*([A-H]{1,4})'),
        re.compile(u'^\\s*([A-H]{1,4})\\s*(?=解析|【|$|\\s{2,})')]
rows = c.execute("""SELECT id,resource_id,answer FROM questions WHERE qtype='multi'""").fetchall()
fix = []
for r in rows:
    ans = (r['answer'] or u'').strip()
    if re.fullmatch(u'[A-H]{1,4}', ans):
        continue
    got = ''
    for p in PATS:
        m = p.search(ans)
        if m:
            got = ''.join(sorted(set(m.group(1))))
            break
    if got:
        fix.append((r['id'], r['resource_id'], ans, got))
print('multi %d 条，答案非纯字母 %d 条，可取回 %d 条' % (
    len(rows), sum(1 for r in rows if not re.fullmatch(u'[A-H]{1,4}', (r['answer'] or u'').strip())), len(fix)))
for x in fix[:20]:
    print('  q=%s rid=%s %r -> %r' % (x[0], x[1], x[2][:90], x[3]))
if not a.apply:
    print('（dry run）'); sys.exit(0)
now = datetime.datetime.now().isoformat(timespec='seconds')
c.execute('CREATE TABLE IF NOT EXISTS _r15_bak_20261212(qid INT, payload TEXT, at TEXT)')
for qid, rid, old, new in fix:
    c.execute('INSERT OR REPLACE INTO _r15_bak_20261212(qid,payload,at) VALUES(?,?,?)',
              (qid, json.dumps({'id': qid, 'resource_id': rid, 'answer': old}, ensure_ascii=False), now))
    c.execute('UPDATE questions SET answer=?, has_answer=1 WHERE id=?', (new, qid))
c.commit()
print('已修正 %d 条，备份 _r15_bak_20261212' % len(fix))

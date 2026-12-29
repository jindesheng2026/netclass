# -*- coding: utf-8 -*-
"""FX 后遗留碎片体检：1,681 卷里末行像公式碎片的题有多少、长什么样"""
import sqlite3, sys, re, collections
sys.stdout.reconfigure(encoding='utf-8')
IMG = re.compile(u'【(?:IMG|FIG):[^】]+】')
CJK = re.compile(u'[\u4e00-\u9fff]')
c = sqlite3.connect(r'data\app.db'); c.row_factory = sqlite3.Row
rids = {r[0] for r in c.execute('SELECT DISTINCT rid FROM _fx_bak_20261212')}
print('覆盖卷', len(rids))
rows = c.execute("""SELECT q.id,q.resource_id,q.seq,q.stem,r.subject,r.grade
 FROM questions q JOIN resources r ON r.id=q.resource_id
 WHERE q.pickable=1""").fetchall()
rows = [r for r in rows if r['resource_id'] in rids]
print('在池题', len(rows))

def last_frag(s):
    lines = [l for l in (s or u'').split(u'\n') if l.strip()]
    if not lines:
        return ''
    last = IMG.sub(u'', lines[-1]).strip()
    if not last or len(last) > 40:
        return ''
    if last and len(CJK.findall(last)) / float(len(last)) < 0.35:
        return last
    return ''

stat = collections.Counter(); subj = collections.Counter()
samples = []
for r in rows:
    subj[r['subject']] += 1
    f = last_frag(r['stem'])
    if f:
        stat['frag'] += 1
        if len(samples) < 25:
            samples.append((r['id'], r['resource_id'], r['subject'], f, (r['stem'] or '')))
print('碎片题 %d / %d = %.1f%%' % (stat['frag'], len(rows), 100.0 * stat['frag'] / max(1, len(rows))))
print('科目分布', dict(subj.most_common(6)))
print()
for s in samples[:25]:
    print('--- q=%s rid=%s %s' % (s[0], s[1], s[2]))
    print('  末行碎片:', repr(s[3][:60]))
    print('  全题干  :', repr(re.sub(r'\n', '|', s[4])[:140]))

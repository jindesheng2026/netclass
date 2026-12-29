# -*- coding: utf-8 -*-
u"""无答案题里，有多少能从自己的解析里确定抽回答案"""
import sqlite3, re, sys, collections
sys.stdout.reconfigure(encoding='utf-8')
c = sqlite3.connect(r'E:\jin\netclass\data\app.db', timeout=60)
c.row_factory = sqlite3.Row

PAT = re.compile(u'故答案为\\s*[：:]?\\s*([^\\s，,。；;：:]{1,20})|正确答案(?:是|为)?\\s*[：:]?\\s*([^\\s，,。；;：:]{1,20})|故选\\s*[：:]?\\s*([A-D])')
rows = c.execute("SELECT id,resource_id,qtype,answer,analysis,options FROM questions "
                 "WHERE pickable=1 AND has_answer=0 AND analysis IS NOT NULL AND LENGTH(analysis)>6").fetchall()
print(u'无答案在池且有解析 %d 条' % len(rows))
hit = collections.Counter()
ok = []
for r in rows:
    m = PAT.search(r['analysis'] or u'')
    if not m:
        continue
    v = next(g for g in m.groups() if g) if any(m.groups()) else u''
    v = (v or u'').strip().strip(u'．。.')
    if not v or v.startswith(u'【') or v.startswith(u'('):
        hit['抽到杂项，跳过'] += 1
        continue
    if r['qtype'] == 'choice' and not re.fullmatch(u'[A-D]', v):
        hit['choice 但抽到的不是字母，跳过'] += 1
        continue
    if r['qtype'] == 'judge' and v not in (u'对', u'错', u'正确', u'错误', u'√', u'×'):
        hit['judge 但抽到的不是对错，跳过'] += 1
        continue
    hit['可回补'] += 1
    ok.append((r, v))
for k, v in hit.most_common():
    print(u'  %-32s %d' % (k, v))
print(u'\n样本：')
for r, v in ok[:12]:
    print(u'  #%s q=%s → %r   (解析尾: %s)' % (r['id'], r['qtype'], v,
          (r['analysis'] or u'')[-60:].replace(u'\n', u' ')))

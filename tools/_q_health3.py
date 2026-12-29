# -*- coding: utf-8 -*-
u"""体检三：choice 答案非 ABCD 到底是多选还是坏答案"""
import sqlite3, re, sys, collections
sys.stdout.reconfigure(encoding='utf-8')
c = sqlite3.connect(r'E:\jin\netclass\data\app.db', timeout=60)
c.row_factory = sqlite3.Row

print(u'multi 答案样例：')
for r in c.execute("SELECT id,answer FROM questions WHERE pickable=1 AND qtype='multi' AND has_answer=1 LIMIT 8"):
    print(u'  #%s %r' % (r['id'], r['answer']))

rows = c.execute("SELECT id,resource_id,seq,qtype,answer,options FROM questions WHERE pickable=1 AND qtype='choice' "
                 "AND has_answer=1 AND UPPER(TRIM(answer)) NOT IN ('A','B','C','D')").fetchall()
print(u'\nchoice 非 ABCD 共 %d 条' % len(rows))
cnt = collections.Counter()
bad_dup = []
for r in rows:
    a = (r['answer'] or u'').strip().upper()
    if re.fullmatch(u'[A-D]{2,4}', a):
        if len(set(a)) < len(a):
            cnt['dup_同字母重复(坏)'] += 1; bad_dup.append(r)
        else:
            cnt['multi_多选答案'] += 1
    else:
        cnt['other_其他'] += 1
for k, v in cnt.most_common():
    print(u'  %-22s %d' % (k, v))

print(u'\n--- 同字母重复（明显坏答案）样本 ---')
for r in bad_dup[:8]:
    print(u'  #%s rid=%s ans=%r opt=%s' % (r['id'], r['resource_id'], r['answer'], (r['options'] or '')[:100]))

print(u'\n--- other 样本 ---')
for r in [x for x in rows if x not in bad_dup][:0]:
    pass

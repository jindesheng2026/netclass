# -*- coding: utf-8 -*-
u"""R15 分卷核查：双字母答案里，哪些卷真有非法组合（同字母重复/长度>4）"""
import sqlite3, re, sys, collections
sys.stdout.reconfigure(encoding='utf-8')
c = sqlite3.connect(r'E:\jin\netclass\data\app.db', timeout=60)
c.row_factory = sqlite3.Row
rows = c.execute("SELECT id,resource_id,seq,answer FROM questions WHERE pickable=1 AND qtype='choice' "
                 "AND has_answer=1 AND UPPER(TRIM(answer)) NOT IN ('A','B','C','D')").fetchall()
by = collections.defaultdict(list)
for r in rows:
    by[r['resource_id']].append(r)

clean, dirty = [], []
for rid, lst in by.items():
    bad = [r for r in lst if not re.fullmatch(u'[A-D]{2,4}', (r['answer'] or u'').strip().upper())
           or len(set((r['answer'] or u'').strip().upper())) < len((r['answer'] or u'').strip().upper())]
    (dirty if bad else clean).append((rid, lst, bad))

print(u'干净卷（全是合法多选组合）%d 卷 / %d 题' % (len(clean), sum(len(x[1]) for x in clean)))
print(u'可疑卷（含非法组合）      %d 卷 / %d 题' % (len(dirty), sum(len(x[1]) for x in dirty)))
print(u'\n可疑卷前 8：')
for rid, lst, bad in sorted(dirty, key=lambda x: -len(x[1]))[:8]:
    print(u'  rid=%s 题%d 非法%d  答案样本: %s' % (rid, len(lst), len(bad),
          u' '.join(x['answer'] for x in lst[:12])))
print(u'\n干净卷前 8：')
for rid, lst, bad in sorted(clean, key=lambda x: -len(x[1]))[:8]:
    print(u'  rid=%s 题%d  答案样本: %s' % (rid, len(lst), u' '.join(x['answer'] for x in lst[:12])))

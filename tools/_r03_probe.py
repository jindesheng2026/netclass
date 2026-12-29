# -*- coding: utf-8 -*-
"""R03 诊断：找出「答案有完整解题过程、题干却没有填空位」的 fill/judge 题"""
import sqlite3, re
from collections import Counter
DB = r'E:\jin\netclass\data\app.db'
c = sqlite3.connect(DB)
c.row_factory = sqlite3.Row

BLANK = re.compile(u'（\\s*）|\\(\\s*\\)|＿+|____|___')
PROC = re.compile(u'解：|答：|故答案为|证明：|分析：')
QEND = re.compile(u'求[^。？?]{0,30}[？?。]|证明[^。]{0,30}。|计算[^。]{0,30}。|说明理由|写出[^。]{0,20}')

rows = c.execute("SELECT id,resource_id,qtype,stem,answer FROM questions WHERE qtype IN ('fill','judge') "
                 "AND has_answer=1 AND LENGTH(answer)>18").fetchall()
cat = Counter()
samples = {}
for r in rows:
    s, a = r['stem'] or '', r['answer'] or ''
    if not (PROC.search(a) or '故答案为' in a):
        continue
    has_blank = bool(BLANK.search(s))
    qend = bool(QEND.search(s.strip()[-60:]))
    k = ('有填空线' if has_blank else '无填空线') + '/' + ('问句结尾' if qend else '非问句')
    cat[k] += 1
    samples.setdefault(k, []).append('#%d %s len=%d 题:%s' % (r['id'], r['qtype'], len(a),
                                                              s.replace('\n', ' ')[:44]))
print('带解题过程的长答案 fill/judge 共 %d 题' % sum(cat.values()))
for k, v in cat.most_common():
    print('\n%-20s %d' % (k, v))
    for x in samples[k][:4]:
        print('   ' + x)
c.close()

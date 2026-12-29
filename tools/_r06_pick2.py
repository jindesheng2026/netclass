# -*- coding: utf-8 -*-
"""R06 里 OCR 不含答案关键词的 26 条：逐条列出，供人眼看图"""
import csv, os, re, sys, sqlite3
sys.stdout.reconfigure(encoding='utf-8')
ROOT = r'E:\jin\netclass'
rows = list(csv.DictReader(open(os.path.join(ROOT, 'data', 'export', 'R06_分型_20261211.csv'), encoding='utf-8-sig')))
KW = ('解析', '答案', '故选', '解：', '答：', '正确答案', '分析', '详解', '【解】', '【答】')
c = sqlite3.connect(os.path.join(ROOT, 'data', 'app.db')); c.row_factory = sqlite3.Row
n = 0
for r in rows:
    if any(k in (r['OCR'] or '') for k in KW):
        continue
    n += 1
    q = c.execute('SELECT id,seq,qtype,stem,answer,has_answer,pickable FROM questions WHERE id=?',
                  (int(r['题id']),)).fetchone()
    if not q:
        print('%s 已删' % r['题id']); continue
    fp = os.path.join(ROOT, 'data', 'media', r['卷id'], r['图名'])
    print('-' * 80)
    print('%d) #%s 卷%s %s %s 图=%s %.0fKB' % (n, q['id'], r['卷id'], (r['卷名'] or '')[:22],
          r['学科'], r['图名'], os.path.getsize(fp) / 1024 if os.path.exists(fp) else 0))
    print('   qtype=%s answer=%r has_answer=%s pickable=%s' % (q['qtype'], q['answer'], q['has_answer'], q['pickable']))
    print('   stem: %s' % (q['stem'] or '')[:220].replace('\n', ' ⏎ '))
    print('   OCR : %s' % (r['OCR'] or '(空)')[:60])
print('合计 %d 条' % n)

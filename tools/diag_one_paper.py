# -*- coding: utf-8 -*-
"""单卷解析诊断：原文结构 + 答案区识别 + 解析结果

用法：python tools/diag_one_paper.py <资源id>
"""
import os
import re
import sqlite3
import sys
import tempfile

ROOT = r'E:\jin\netclass'
os.chdir(ROOT)
sys.path.insert(0, ROOT)

import parser  # noqa: E402
import textkit  # noqa: E402

RID = int(sys.argv[1])
c = sqlite3.connect('data/app.db')
c.row_factory = sqlite3.Row
r = c.execute('SELECT * FROM resources WHERE id=?', (RID,)).fetchone()
print('资源', RID, r['name'])
print('  ext=%s status=%s 题=%s 答案=%s 大小=%s' % (r['ext'], r['parse_status'],
                                               r['question_count'], r['answer_count'], r['size']))
tmp = tempfile.mkdtemp(prefix='diag_')
lines, images = textkit.extract_text_lines(r['path'], tmp, 'd%d' % RID)
print('文本行数 %d，字 %d，图 %d' % (len(lines), sum(len(x) for x in lines), len(images)))
ai = parser.detect_answer_start(lines)
print('detect_answer_start ->', ai)
if ai:
    print('  --- 答案区首 12 行 ---')
    for x in lines[ai:ai + 12]:
        print('   |', x[:100])
print('  --- 末尾 12 行 ---')
for x in lines[-12:]:
    print('   |', x[:100])
hits = [(i, x[:80]) for i, x in enumerate(lines)
        if re.search(r'【答案】|故答案为|参考答案|答案[:：]', x)]
print('答案痕迹 %d 处，前 8 处：' % len(hits))
for i, x in hits[:8]:
    print('   %4d | %s' % (i, x))

parser.MEDIA_DIR = tmp
st, qs, msg, quality = parser.parse_resource(dict(r))
print('\n解析结果：%s，%s，质量 %s' % (st, msg, quality))
for q in qs[:8]:
    print('  #%s [%s] %s … 答案=%r' % (q.get('seq'), q.get('qtype'), (q.get('stem') or '')[:40],
                                   (q.get('answer') or '')[:40]))
try:
    textkit.close_word()
except Exception:
    pass

# -*- coding: utf-8 -*-
"""深挖两类：A 原文有答案段却没抽出来（看结构）；B 同目录答案版是否同主题。"""
import os
import random
import re
import sys

sys.stdout.reconfigure(encoding="utf-8")
ROOT = r"E:\jin\netclass"
sys.path.insert(0, ROOT)
os.chdir(ROOT)
import answer_fill
import db
import parser
import textkit

ANS_KEY = re.compile(r'(参考答案|答案与解析|答案及解析|【答案】|答案：|答案:|解析：|解析:|正确答案)')
ANS_TAIL = re.compile(r'(参考答案|答案与解析|答案及解析|【答案】)')
ANS_FILE = re.compile(r'(答案|解析|教师版|详解)')

for rid in (16020, 44598, 35268):
    r = db.q1("SELECT * FROM resources WHERE id=?", (rid,))
    print('=== A %d %s' % (rid, (r['name'] or '')[:50]))
    print('  题数', r['question_count'], '答案数', r['answer_count'], '| parse_msg:', (r['parse_msg'] or '')[:60])
    try:
        lines = textkit.extract_text_lines(r['path'])[0]
    except Exception as e:
        print('  读不出', e)
        continue
    hits = [i for i, l in enumerate(lines) if ANS_KEY.search(l or '')]
    print('  总行 %d，答案关键词行 %d 处，首处 %s' % (len(lines), len(hits), hits[:5]))
    if hits:
        for i in hits[:3]:
            print('    ...', re.sub(r'【IMG:[^】]*】', '[图]', lines[i])[:100])
    a = parser.detect_answer_start(lines)
    print('  detect_answer_start =', a)
    for l in lines[-6:]:
        print('  尾|', re.sub(r'【IMG:[^】]*】', '[图]', l)[:90])
    print()

print('\n===== B 类：目录里的答案文件是否同主题 =====')
rows = db.qall("""SELECT * FROM resources WHERE parse_status='noanswer' AND question_count>0""")
random.seed(7)
shown = 0
for r in random.sample(rows, 400):
    d = os.path.dirname(r['path'] or '')
    if not d or not os.path.isdir(d):
        continue
    try:
        fs = [f for f in os.listdir(d) if f != os.path.basename(r['path'])
              and os.path.splitext(f)[1].lower() in ('.doc', '.docx', '.pdf') and ANS_FILE.search(f)]
    except Exception:
        continue
    if not fs:
        continue
    key = answer_fill._stem_key(r['name'])
    same = [f for f in fs if answer_fill._stem_key(f)[:12] == key[:12]]
    print('  %6d %-34s | 答案版 %d 个 | 同主题 %d 个 %s' % (
        r['id'], (r['name'] or '')[:32], len(fs), len(same), ('-> ' + same[0][:30]) if same else ''))
    shown += 1
    if shown >= 10:
        break

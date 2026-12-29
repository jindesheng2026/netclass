# -*- coding: utf-8 -*-
"""dump 单卷答案区形态：语文整卷为什么答案配不上"""
import os, re, sys
ROOT = r'E:\jin\netclass'
sys.path.insert(0, ROOT)
os.chdir(ROOT)
import textkit, parser

SRC = r'E:\BaiduNetdiskDownload\初中整理266'
WANT = sys.argv[1] if len(sys.argv) > 1 else '2023年江苏连云港中考语文试卷'

target = None
for root, _, files in os.walk(SRC):
    for f in files:
        if WANT in f and f.lower().endswith(('.docx', '.doc', '.pdf')):
            target = os.path.join(root, f)
            break
    if target:
        break
print('FILE', target)
lines, _ = textkit.extract_text_lines(target, None, 'x', subsup=True)
txt = [x if isinstance(x, str) else str(x) for x in lines]
print('LINES', len(txt))
st = parser.detect_answer_start(txt)
print('ANS_START', st)
ans = txt[st:]
print('ANS_LINES', len(ans))
exp = sum(1 for ln in ans if '【解答】' in ln or '【分析】' in ln or '【详解】' in ln or '【解析】' in ln)
hb = any('【答案】' in ln for ln in ans)
print('has_block', hb, 'explain', exp)
for i, ln in enumerate(ans[:30]):
    print('  %02d| %s' % (i, ln[:120]))
qs = parser.parse_lines(txt, '', '语文')
print('QS', len(qs), 'ANS', sum(1 for q in qs if q.get('has_answer')))
for q in qs[:30]:
    print('  q sec=%s num=%s ans=%r' % (q.get('_sec'), q.get('_num'), (q.get('answer') or '')[:40]))

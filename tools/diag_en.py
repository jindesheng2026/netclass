# -*- coding: utf-8 -*-
"""诊断单卷：按科目解析，dump 答案区与题号形态
  python tools/diag_en.py "Unit 4（测试卷）" 英语
"""
import os, re, sys
ROOT = r'E:\jin\netclass'
sys.path.insert(0, ROOT); os.chdir(ROOT)
import textkit, parser

SRC = r'E:\BaiduNetdiskDownload\初中整理266'
want = sys.argv[1]
subj = sys.argv[2] if len(sys.argv) > 2 else '英语'
target = None
for root, _, files in os.walk(SRC):
    for f in files:
        if want in f and f.lower().endswith(('.docx', '.doc', '.pdf')):
            target = os.path.join(root, f); break
    if target: break
print('FILE', target)
lines, _ = textkit.extract_text_lines(target, None, 'x', subsup=True)
txt = [x if isinstance(x, str) else str(x) for x in lines]
print('LINES', len(txt), '| NUM_LINE 命中', sum(1 for l in txt if parser.NUM_LINE.match(l)))
st = parser.detect_answer_start(txt)
print('ANS_START', st)
ans = txt[st:] if st else []
print('ANS_LINES', len(ans))
for i, ln in enumerate(ans[:25]):
    print('  %02d| %s' % (i, ln[:110]))
qs = parser.parse_lines(txt, '', subj)
print('QS', len(qs), 'ANS', sum(1 for q in qs if q.get('has_answer')))
for q in qs[:8]:
    print('   q [%s] ans=%r | stem=%r' % (q.get('qtype'), (q.get('answer') or '')[:40], (q.get('stem') or '')[:40]))

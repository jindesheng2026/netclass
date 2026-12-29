# -*- coding: utf-8 -*-
"""英语/语文整卷批量诊断：定位答案区识别率与合并失败原因"""
import os, re, sys
ROOT = r'E:\jin\netclass'
sys.path.insert(0, ROOT); os.chdir(ROOT)
import textkit, parser

SRC = r'E:\BaiduNetdiskDownload\初中整理266'
EXAM = re.compile(r'期末|期中|月考|单元(检测|测试|卷)|模拟|一模|二模|中考|真题|联考|统考|阶段')
JUNK = re.compile(r'专项|专题|练习|讲义|学案|知识点|清单|总结|归纳|背诵|提纲|答案|解析|听力|词汇|单词|作文|原卷|学生版')

def pick(subj, n):
    out = []
    for root, _, files in os.walk(SRC):
        rel = os.path.relpath(root, SRC)
        if subj not in rel:
            continue
        for f in files:
            if not f.lower().endswith(('.docx', '.pdf')):
                continue
            if not EXAM.search(f) or JUNK.search(f):
                continue
            p = os.path.join(root, f)
            sz = os.path.getsize(p)
            if 40 * 1024 < sz < 3 * 1024 * 1024:
                out.append(p)
    out.sort(key=os.path.getsize)
    step = max(1, len(out) // n)
    return out[::step][:n]

for subj in ('英语', '语文'):
    print('=' * 16, subj)
    tot_q = tot_a = 0
    for p in pick(subj, 24):
        try:
            lines, _ = textkit.extract_text_lines(p, None, 'x', subsup=True)
        except Exception as e:
            print('  抽取失败', os.path.basename(p)[:34], str(e)[:26]); continue
        txt = [x if isinstance(x, str) else str(x) for x in lines]
        st = parser.detect_answer_start(txt)
        qs = parser.parse_lines(txt, '', subj)
        na = sum(1 for q in qs if q.get('has_answer'))
        tot_q += len(qs); tot_a += na
        tag = '无答案区' if st is None else '答案区@%d' % st
        print('  %-38s %-10s 行%4d 题%3d 答%3d' % (os.path.basename(p)[:38], tag, len(txt), len(qs), na))
    print('  小计 题%d 答%d = %.1f%%' % (tot_q, tot_a, 100.0 * tot_a / max(1, tot_q)))

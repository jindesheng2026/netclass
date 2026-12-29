# -*- coding: utf-8 -*-
"""诊断语文/英语解析失败点：dump 抽取文本形态、题号命中、答案区识别。"""
import os, re, sys
ROOT = r'E:\jin\netclass'
sys.path.insert(0, ROOT)
os.chdir(ROOT)
import textkit, parser

SAMPLES = [
    (r'E:\BaiduNetdiskDownload\初中整理266\九年级\中考专项\语文中考专项', '语文'),
    (r'E:\BaiduNetdiskDownload\初中整理266\九年级\中考专项\英语中考专项', '英语'),
]

def first(subj, base):
    if not os.path.isdir(base):
        return None
    best = []
    for root, _, files in os.walk(base):
        for f in files:
            if f.lower().endswith(('.docx', '.doc', '.pdf')) and any(k in f for k in ('期末', '期中', '答案', '解析', '模拟')):
                p = os.path.join(root, f)
                try:
                    best.append((os.path.getsize(p), p))
                except OSError:
                    pass
    return sorted(best)[0][1] if best else None

for base, subj in SAMPLES:
    p = first(subj, base)
    if not p:
        print(subj, '无样本'); continue
    print('=' * 20, subj, os.path.basename(p))
    lines, imgs = textkit.extract_text_lines(p, None, 'x', subsup=True)
    txt = [x if isinstance(x, str) else str(x) for x in lines]
    print('行数 %d  字数 %d  图 %d' % (len(txt), sum(len(x) for x in txt), len(imgs)))
    hit = [x for x in txt if parser.NUM_LINE.match(x)]
    print('NUM_LINE 命中行 %d / %d' % (len(hit), len(txt)))
    astart = parser.detect_answer_start(txt)
    print('答案区起点: %s' % astart)
    print('--- 前 25 行原文 ---')
    for x in txt[:25]:
        print('  |', x[:95])
    print('--- 命中题号的行（前 12）---')
    for x in hit[:12]:
        print('  #', x[:95])
    qs = parser.parse_lines(txt, '', subj)
    print('解析结果: %d 题, 有答案 %d' % (len(qs), sum(1 for q in qs if q.get('has_answer'))))
    for q in qs[:3]:
        print('   Q%d [%s] %s | 答:%s' % (q['seq'], q.get('qtype'), q['stem'][:40], (q.get('answer') or '')[:20]))
    print()

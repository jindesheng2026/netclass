# -*- coding: utf-8 -*-
"""核验 6 项新增能力在代码里的落地状态"""
import os, re, glob
ROOT = r'E:\jin\netclass'
FILES = ['parser.py', 'textkit.py', 'paper_class.py', 'qclean.py', 'ingest.py']
PAT = {
    '1_run级结构': r'w:r\b|rPr|\.runs|run_text',
    '2_OMML': r'oMath|OMML|omml',
    '3_状态机': r'state\s*=|STATE|阶段机|_state',
    '4_同源交叉': r'src_fp|同源|sibling|same_src',
    '5_坐标绑定': r'bbox|\.rect|x0|y0|page\.get_text',
    '6_golden': r'golden',
    '6_边界日志': r'Trace|trace\.',
}
for k, p in PAT.items():
    hits = []
    for f in FILES:
        fp = os.path.join(ROOT, f)
        if not os.path.exists(fp):
            continue
        txt = open(fp, encoding='utf-8-sig', errors='ignore').read()
        n = len(re.findall(p, txt))
        if n:
            hits.append('%s:%d' % (f, n))
    tp = glob.glob(os.path.join(ROOT, 'tools', '*.py'))
    tn = sum(len(re.findall(p, open(x, encoding='utf-8-sig', errors='ignore').read())) for x in tp)
    print('%-12s 核心: %s | tools: %d' % (k, ', '.join(hits) or '无', tn))

# -*- coding: utf-8 -*-
"""用正规整卷（期末/期中/模拟，名字不含答案解析讲义）复测语文/英语解析能力。"""
import os, re, sys
ROOT = r'E:\jin\netclass'
sys.path.insert(0, ROOT)
os.chdir(ROOT)
import textkit, parser

SRC = r'E:\BaiduNetdiskDownload\初中整理266'
BAD = re.compile(r'答案|解析|讲义|知识点|考点|汇总|归纳|总结|清单|练习册|课时|学案|词表|词组|范文|素材|答题卡|课件')
GOOD = re.compile(r'期末|期中|模拟|月考|联考|质量监测|统考|检测')

def pick(subj_key, n=3):
    out = []
    for root, _, files in os.walk(SRC):
        if subj_key not in os.path.basename(root) and subj_key not in root[-20:]:
            continue
        for f in files:
            if not f.lower().endswith(('.docx', '.doc', '.pdf')):
                continue
            if BAD.search(f) or not GOOD.search(f):
                continue
            p = os.path.join(root, f)
            try:
                sz = os.path.getsize(p)
            except OSError:
                continue
            if 60 * 1024 < sz < 3 * 1024 * 1024:
                out.append((sz, p))
        if len(out) > 200:
            break
    return [p for _, p in sorted(out)[:n]]

for subj in ('语文', '英语'):
    ps = pick(subj)
    print('=' * 16, subj, '取到 %d 份' % len(ps))
    for p in ps:
        try:
            lines, imgs = textkit.extract_text_lines(p, None, 'x', subsup=True)
        except Exception as e:
            print('  抽取失败', os.path.basename(p)[:40], e); continue
        txt = [x if isinstance(x, str) else str(x) for x in lines]
        hit = [x for x in txt if parser.NUM_LINE.match(x)]
        astart = parser.detect_answer_start(txt)
        qs = parser.parse_lines(txt, '', subj)
        nans = sum(1 for q in qs if q.get('has_answer'))
        print('  %-42s 行%4d 字%6d 题号%3d 答案区%s -> 题%2d 答%2d' % (
            os.path.basename(p)[:42], len(txt), sum(len(x) for x in txt),
            len(hit), '有' if astart is not None else '无', len(qs), nans))
        if not hit:
            print('      前 6 行:', ' / '.join(x[:40] for x in txt[:6]))

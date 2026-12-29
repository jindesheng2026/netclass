# -*- coding: utf-8 -*-
"""语文/英语 各 20 卷回归：对比改动前后的题数与答案数。

  python tools/reg_cn_en.py            # 当前解析器
"""
import os, re, sys, json
ROOT = r'E:\jin\netclass'
sys.path.insert(0, ROOT)
os.chdir(ROOT)
import textkit, parser

SRC = r'E:\BaiduNetdiskDownload\初中整理266'
BAD = re.compile(r'答案|解析|讲义|知识点|考点|汇总|归纳|总结|清单|练习册|课时|学案|词表|词组|范文|素材|答题卡|课件|作文模板')
GOOD = re.compile(r'期末|期中|模拟|月考|联考|质量监测|统考|检测|试卷')


def pick(subj, n=20):
    out = []
    for root, _, files in os.walk(SRC):
        if subj not in root:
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
            if 50 * 1024 < sz < 4 * 1024 * 1024:
                out.append((sz, p))
        if len(out) > 400:
            break
    # 隔开取样，避免全是一个学校的卷
    ss = sorted(out)
    step = max(1, len(ss) // n)
    return [p for _, p in ss[::step][:n]]


for subj in ('语文', '英语'):
    ps = pick(subj)
    print('=' * 18, subj, len(ps), '份')
    tot_q = tot_a = 0
    rows = []
    for p in ps:
        try:
            lines, _ = textkit.extract_text_lines(p, None, 'x', subsup=True)
        except Exception as e:
            print('  抽取失败', os.path.basename(p)[:36], str(e)[:30]); continue
        txt = [x if isinstance(x, str) else str(x) for x in lines]
        qs = parser.parse_lines(txt, '', subj)
        na = sum(1 for q in qs if q.get('has_answer'))
        tot_q += len(qs); tot_a += na
        rows.append((os.path.basename(p)[:40], len(qs), na))
        print('  %-40s 题%3d 答%3d' % (rows[-1][0], len(qs), na))
    print('  小计: 题 %d  答 %d  答案率 %.1f%%' % (tot_q, tot_a, 100.0 * tot_a / max(1, tot_q)))
    json.dump(rows, open(os.path.join(ROOT, 'data', 'reg_%s.json' % subj), 'w', encoding='utf-8'), ensure_ascii=False)

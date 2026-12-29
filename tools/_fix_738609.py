# -*- coding: utf-8 -*-
"""738609《2026 中考考前最后一课 化学(解析版)》单卷重解析

问题：整卷分两段——前面 3,900 行是答题技巧讲义，后面「冲刺·终极预测练」才是真题，
      且真题分 6 个专题、每个专题题号从 1 重新开始。
      旧解析把讲义切成 150+ 条"判断题/solve"，答案按题号错配（318 题只有 58 有答案）。

做法：只解析「冲刺·终极预测练」起的 6 个专题，逐个块独立切题（各自题号从 1 起），
      合并后按题号顺序重编 seq，答案内嵌【答案】直接抽。

干跑：python tools\_fix_738609.py
写库：python tools\_fix_738609.py --write
"""
import sys, os, re, json, time, sqlite3
sys.stdout.reconfigure(encoding="utf-8")
sys.path.insert(0, r"E:\jin\netclass")

WRITE = "--write" in sys.argv
RID = 738609
DB = r"E:\jin\netclass\data\app.db"
MEDIA = r"E:\jin\netclass\data\media"

import textkit, parser, ingest

# 6 个压轴专题：标题行 -> 结束行（下一个专题标题或讲义开始）
SPECS = [
    ('选择题压轴预测20题', 20),
    ('坐标图像题压轴预测15题', 15),
    ('工艺流程题压轴预测20题', 20),
    ('填空题压轴预测10题', 10),
    ('实验探究题压轴预测10题', 10),
    ('计算题压轴预测10题', 10),
]


def main():
    c = sqlite3.connect(DB)
    c.row_factory = sqlite3.Row
    r = c.execute('SELECT * FROM resources WHERE id=?', (RID,)).fetchone()
    if not r:
        print('资源不存在'); return
    print('卷名:', r['name'])
    print('旧状态:', r['parse_status'], '题', r['question_count'], '答案', r['answer_count'], '质量', r['quality'])

    media_dir = os.path.join(MEDIA, str(RID))
    os.makedirs(media_dir, exist_ok=True)
    lines, images = textkit.extract_text_lines(r['path'], media_dir, 'p%d' % RID, subsup=True)
    textkit.convert_wmf_to_png(media_dir)
    ls = parser.clean_lines(lines)
    print('总行:', len(ls), '| 抽出图:', len(images))

    # 定位专题标题
    pos = {}
    for title, _n in SPECS:
        for i, x in enumerate(ls):
            if x.strip() == title or x.strip().startswith(title):
                pos[title] = i
                break
    missing = [t for t, _ in SPECS if t not in pos]
    if missing:
        print('!! 未找到专题标题:', missing)
        return
    order = [t for t, _ in SPECS]
    # 每块结束：下一个专题起点；最后一块到「临场答题攻略」讲义前
    starts = [(t, pos[t]) for t in order]
    end_last = len(ls)
    for i in range(pos[order[-1]] + 1, len(ls)):
        if '答题攻略' in ls[i]:
            end_last = i
            break

    allq = []
    for k, (title, n_expect) in enumerate(SPECS):
        a = pos[title]
        b = pos[order[k + 1]] if k + 1 < len(order) else end_last
        qs = parser.parse_lines(ls[a:b], unit_hint='', subject='化学')
        n_ans = sum(1 for q in qs if q.get('has_answer'))
        flag = '' if len(qs) == n_expect else '  ← 题数不符'
        print(f'  {title:<16} 行{a}-{b} 出题 {len(qs):>2}/{n_expect} 有答案 {n_ans:>2}{flag}')
        allq += qs

    # 按题号顺序重编
    for i, q in enumerate(allq, 1):
        q['seq'] = i
        # 图片：只保留 media 目录里真实存在的
        fixed = []
        for fn in q.get('images') or []:
            alt = os.path.splitext(fn)[0] + '.png'
            if fn.lower().endswith(('.wmf', '.emf')) and os.path.exists(os.path.join(media_dir, alt)):
                fn = alt
            if os.path.exists(os.path.join(media_dir, fn)):
                fixed.append(fn)
        q['images'] = fixed

    n_ans = sum(1 for q in allq if q.get('has_answer'))
    choice_qs = [q for q in allq if q['qtype'] in ('choice', 'multi')]
    sane = sum(1 for q in choice_qs if 2 <= len(q['options']) <= 5)
    opt_rate = (sane / float(len(choice_qs))) if choice_qs else 1.0
    ans_rate = n_ans / float(len(allq))
    q_rate = min(1.0, len(allq) / 10.0)
    quality = int(round((0.55 * ans_rate + 0.3 * opt_rate + 0.15 * q_rate) * 100))
    print(f'\n合计 {len(allq)} 题，有答案 {n_ans}，质量分 {quality}')
    from collections import Counter
    print('题型:', dict(Counter(q['qtype'] for q in allq)))
    print('\n抽样（第 1 / 21 / 36 / 46 题）：')
    for idx in (0, 20, 35, 45):
        q = allq[idx]
        print(f"  #{q['seq']} {q['qtype']} ans={q.get('has_answer')} 选项{len(q['options'])}")
        print('     stem:', (q['stem'] or '')[:90].replace('\n', ' '))
        print('     ans :', (q['answer'] or '')[:70].replace('\n', ' '))

    if not WRITE:
        print('\n[干跑] 未写库。加 --write 执行。')
        return

    # 备份旧题
    old = [dict(x) for x in c.execute('SELECT * FROM questions WHERE resource_id=? ORDER BY seq', (RID,))]
    bdir = r'E:\jin\netclass\data\backup'
    os.makedirs(bdir, exist_ok=True)
    bp = os.path.join(bdir, '卷738609_重解析前_%s.json' % time.strftime('%Y%m%d_%H%M%S'))
    with open(bp, 'w', encoding='utf-8') as f:
        json.dump(old, f, ensure_ascii=False)
    print('\n旧题已备份:', bp, len(old), '条')
    c.close()

    msg = '题目 %d，有答案 %d，文本 %d 字，质量 %d（按「冲刺·终极预测练」6 专题重解析）' % (
        len(allq), n_ans, sum(len(x) for x in lines), quality)
    tag = ingest.save_questions(RID, allq, 'parsed', msg, quality, force=True)
    print('写库结果:', tag, '|', msg)


if __name__ == '__main__':
    main()

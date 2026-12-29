# -*- coding: utf-8 -*-
"""盯着配对补 dry 跑完，自动生成「写库前核对表」。

用法（后台跑着就行）：
    python -u tools/watch_pair.py

检测 data/_pair_dry.log 出现「清单已出」即视为 dry 完成，然后统计
data/配对补解析_清单.csv + data/_pair_full.json，输出：
    data/配对补_核对表.md   人看的
    data/配对补_核对表.csv  机读的（每条题一行）
"""
import csv
import json
import os
import re
import time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(ROOT)

LOG = 'data/_pair_dry.log'
OUT_MD = 'data/配对补_核对表.md'
OUT_CSV = 'data/配对补_核对表.csv'

SUP = re.compile(r'[²³⁴⁵⁶⁷⁸⁹⁰¹]')


def log_done():
    if not os.path.exists(LOG):
        return None
    with open(LOG, encoding='utf-8', errors='ignore') as fh:
        tail = fh.read()[-20000:]
    if '清单已出' in tail:
        line = [l for l in tail.splitlines() if '清单已出' in l]
        return line[-1].strip() if line else '完成'
    return None


def wait_done():
    t0 = time.time()
    while True:
        d = log_done()
        if d:
            return d
        if time.time() - t0 > 10 * 3600:
            return '超时 10 小时仍未出现完成标志，可能有异常，请人工查看 data/_pair_dry.log'
        time.sleep(60)


def main():
    if '--now' in __import__('sys').argv:
        summary = '（--now 预览，不等 dry 完成，_pair_full.json 可能是旧版，抽检解析会缺）'
    else:
        summary = wait_done()
    time.sleep(5)          # 等 _pair_full.json 落盘
    rows = []
    if os.path.exists('data/配对补解析_清单.csv'):
        with open('data/配对补解析_清单.csv', encoding='utf-8-sig') as fh:
            rows = list(csv.DictReader(fh))
    full = {}
    if os.path.exists('data/_pair_full.json'):
        full = {int(k): v for k, v in json.load(open('data/_pair_full.json', encoding='utf-8')).items()}
    miss = []
    if os.path.exists('data/配对补解析_未配上.csv'):
        with open('data/配对补解析_未配上.csv', encoding='utf-8-sig') as fh:
            miss = list(csv.DictReader(fh))

    n = len(rows)
    n_ana = sum(1 for r in rows if r.get('取到解析') == 'Y')
    n_ans = sum(1 for r in rows if r.get('取到答案') == 'Y')
    vols = len({r['rid'] for r in rows})

    def ln_of(qid):
        it = full.get(int(qid)) or {}
        return len((it.get('analysis') or '').strip())

    lens = [ln_of(r['qid']) for r in rows if r.get('取到解析') == 'Y']
    b1 = sum(1 for x in lens if x < 50)
    b2 = sum(1 for x in lens if 50 <= x < 150)
    b3 = sum(1 for x in lens if 150 <= x < 400)
    b4 = sum(1 for x in lens if x >= 400)
    has_dian = sum(1 for r in rows if '点睛' in ((full.get(int(r['qid'])) or {}).get('analysis') or ''))
    has_fx = sum(1 for r in rows if '【分析】' in ((full.get(int(r['qid'])) or {}).get('analysis') or ''))
    ans_jj = sum(1 for r in rows if '见解析' in (r.get('新答案') or ''))

    lines = []
    lines.append('# 配对补 dry 核对表\n')
    lines.append('- 生成时间：%s' % time.strftime('%Y-%m-%d %H:%M:%S'))
    lines.append('- 脚本汇总：%s' % summary)
    lines.append('- 清单条数：**%d** 题，涉及 **%d** 卷' % (n, vols))
    lines.append('- 取到答案 %d 题（%.1f%%），取到解析 %d 题（%.1f%%）'
                 % (n_ans, 100.0 * n_ans / max(1, n), n_ana, 100.0 * n_ana / max(1, n)))
    lines.append('- 完全配不上的卷：**%d** 个' % len(miss))
    lines.append('')
    lines.append('## 解析长度分布（判断是不是一句话敷衍）\n')
    lines.append('| 长度 | 题数 | 占比 |')
    lines.append('|---|---|---|')
    for lbl, v in (('<50 字', b1), ('50–150 字', b2), ('150–400 字', b3), ('≥400 字', b4)):
        lines.append('| %s | %d | %.1f%% |' % (lbl, v, 100.0 * v / max(1, len(lens))))
    lines.append('')
    lines.append('- 含「【点睛】」：%d 题（%.1f%%）' % (has_dian, 100.0 * has_dian / max(1, n)))
    lines.append('- 含「【分析】」：%d 题（%.1f%%）' % (has_fx, 100.0 * has_fx / max(1, n)))
    lines.append('- 新答案里仍写着「见解析」：%d 题（这类写库时 answer 不会被覆盖，只补解析）' % ans_jj)
    lines.append('')

    if miss:
        lines.append('## 配不上的卷（前 30）\n')
        lines.append('| rid | 卷名 | 原因 |')
        lines.append('|---|---|---|')
        for m in miss[:30]:
            lines.append('| %s | %s | %s |' % (m.get('rid'), (m.get('name') or '')[:50], m.get('why')))
        lines.append('')

    lines.append('## 抽检 20 条（看解析是不是对得上题）\n')
    step = max(1, n // 20)
    picked = rows[::step][:20]
    for r in picked:
        it = full.get(int(r['qid'])) or {}
        ana = (it.get('analysis') or '').strip().replace('\n', ' ')
        lines.append('### #%s ｜ %s' % (r['qid'], (r.get('name') or '')[:40]))
        lines.append('- 答案：%s' % (r.get('新答案') or '').replace('\n', ' ')[:80])
        lines.append('- 解析：%s' % (ana[:420] + ('…' if len(ana) > 420 else '')))
        lines.append('')

    lines.append('## 结论\n')
    lines.append('数据齐不齐看前三行；解析像不像样看长度分布和抽检。'
                 '抽样里出现「解析讲的是别的题」「解析只有一句『见详解』」「答案与解析矛盾」的，'
                 '先别 run，把 qid 挑出来我逐个核。')
    lines.append('')
    if ans_jj:
        lines.append('**一个要注意的点**：有 %d 题的答案栏还是「见解析」（占 %.1f%%）。'
                     '写库时这类题只补解析、不覆盖答案，页面上仍会显示「答案：见解析」，'
                     '但至少下面有完整过程了。想把这部分也补成具体结论，得从解析末尾的'
                     '「答：…」「所以…」里抽，属于另一道工序，要不要做单独说。'
                     % (ans_jj, 100.0 * ans_jj / max(1, n)))
        lines.append('')
    lines.append('确认没问题后执行：`python tools/fill_from_teacher.py run`'
                 '（只 UPDATE answer/analysis/has_answer，原值先备份到 data/_pair_bak.json）')

    with open(OUT_MD, 'w', encoding='utf-8') as fh:
        fh.write('\n'.join(lines))

    with open(OUT_CSV, 'w', encoding='utf-8-sig', newline='') as fh:
        w = csv.writer(fh)
        w.writerow(['qid', 'rid', 'seq', '卷名', '新答案', '解析字数', '解析前200字'])
        for r in rows:
            it = full.get(int(r['qid'])) or {}
            ana = (it.get('analysis') or '').strip().replace('\n', ' ')
            w.writerow([r['qid'], r['rid'], r['seq'], r.get('name', ''),
                        (r.get('新答案') or '').replace('\n', ' ')[:120],
                        len(ana), ana[:200]])

    print('核对表已生成：%s / %s（%d 题 / %d 卷）' % (OUT_MD, OUT_CSV, n, vols), flush=True)


if __name__ == '__main__':
    main()

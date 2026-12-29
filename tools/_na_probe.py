# -*- coding: utf-8 -*-
"""无答案存量账诊断：抽 300 卷看「原文里到底有没有答案」，分三条路径。
只读，不改库。"""
import os
import random
import re
import sys

sys.stdout.reconfigure(encoding="utf-8")
ROOT = r"E:\jin\netclass"
sys.path.insert(0, ROOT)
os.chdir(ROOT)
import db
import textkit

random.seed(20261207)

ANS_KEY = re.compile(r'(参考答案|答案与解析|答案及解析|【答案】|答案：|答案:|解析：|解析:|正确答案)')
ANS_TAIL = re.compile(r'(参考答案|答案与解析|答案及解析|【答案】)')
ANS_FILE = re.compile(r'(答案|解析|教师版|详解)')

rows = db.qall("""SELECT r.id,r.name,r.path,r.ext,r.subject,r.grade FROM resources r
                  WHERE r.parse_status='noanswer' AND r.question_count>0""")
print('有题的 noanswer 卷：%d' % len(rows))

# 分层抽样：按学科配额
from collections import defaultdict
by_sub = defaultdict(list)
for r in rows:
    by_sub[r['subject'] or '?'].append(r)
sample = []
for s, lst in by_sub.items():
    k = max(8, int(300 * len(lst) / len(rows)))
    sample += random.sample(lst, min(k, len(lst)))
print('抽样 %d 卷（%d 个学科）\n' % (len(sample), len(by_sub)))

stat = {'有答案段': 0, '文末有答案段': 0, '无答案关键词': 0, '读不出': 0, '文件缺': 0}
path_a = []   # 原文有答案段但没抽出来 -> 解析器漏抓
path_b = []   # 同目录有答案版文件
path_c = []   # 确实没有
detail = []
for i, r in enumerate(sample, 1):
    p = r['path']
    rec = {'rid': r['id'], 'subject': r['subject'], 'n_ans_lines': 0, 'tail_ans': 0, 'sib': ''}
    if not p or not os.path.exists(p):
        stat['文件缺'] += 1
        detail.append((r, '文件缺', rec))
        continue
    try:
        lines = textkit.extract_text_lines(p)[0]
    except Exception:
        stat['读不出'] += 1
        detail.append((r, '读不出', rec))
        continue
    n_hit = sum(1 for l in lines if ANS_KEY.search(l or ''))
    cut = int(len(lines) * 0.7)
    tail = sum(1 for l in lines[cut:] if ANS_TAIL.search(l or ''))
    rec['n_ans_lines'] = n_hit
    rec['tail_ans'] = tail
    if tail:
        stat['文末有答案段'] += 1
    if n_hit:
        stat['有答案段'] += 1
    else:
        stat['无答案关键词'] += 1
    # 兄弟答案文件
    d = os.path.dirname(p)
    try:
        sib = [f for f in os.listdir(d) if f != os.path.basename(p)
               and os.path.splitext(f)[1].lower() in ('.doc', '.docx', '.pdf') and ANS_FILE.search(f)]
    except Exception:
        sib = []
    rec['sib'] = sib[0] if sib else ''
    if tail or (n_hit >= 10):
        path_a.append(r)
    elif sib:
        path_b.append(r)
    else:
        path_c.append(r)
    detail.append((r, 'ok', rec))
    if i % 50 == 0:
        print('  ...%d' % i, flush=True)

n = len(sample)
print('\n== 抽样结果（%d 卷）==' % n)
for k, v in stat.items():
    print('  %-12s %4d  (%.0f%%)' % (k, v, 100.0 * v / n))
print('\n== 三条路径 ==')
print('  A 原文就有答案段（解析器漏抓）：%d 卷 (%.0f%%)' % (len(path_a), 100.0 * len(path_a) / n))
print('  B 同目录有答案版文件：%d 卷 (%.0f%%)' % (len(path_b), 100.0 * len(path_b) / n))
print('  C 确实没有答案：%d 卷 (%.0f%%)' % (len(path_c), 100.0 * len(path_c) / n))

print('\n== A 类样例（原文有答案段却没抽出来）==')
for r in path_a[:6]:
    print('  %6d %-6s %s' % (r['id'], r['subject'], (r['name'] or '')[:48]))
print('\n== C 类样例（真没答案）==')
for r in path_c[:6]:
    print('  %6d %-6s %s' % (r['id'], r['subject'], (r['name'] or '')[:48]))

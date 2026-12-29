# -*- coding: utf-8 -*-
r"""fix_inline_hdr.py —— 句内插入型版本页眉

分两句尾 / 句中两种：
  句尾（标签后面只剩图片标记或空白）-> 删标签 + 前面的标题段，保留原文
  句中（标签后面还有文字）-> 题干已被页眉切断（如「健 康」），拼接必出病句 -> 出池
默认 dry-run。
"""
import sqlite3, re, sys, csv

DB = r'E:\jin\netclass\data\app.db'
OUT = r'E:\jin\netclass\data\export\句内页眉_20261205.csv'
APPLY = '--apply' in sys.argv

TAG = re.compile(r'[（(]\s*(?:解析版|学生版|原卷版|教师版|答案版)\s*[)）]')
IMG = re.compile(r'【[^】]*】')
TITLE = re.compile(
    r'专题|主题|练习|讲练|讲义|测试|试卷|模拟|单元|复习|提高|培优|'
    r'第[一二三四五六七八九十\d]+[章节讲]|中考|期末|期中|学业水平')
SP = ' \t\u3000\n'
PUNC = re.compile(r'[，。？！；：、]')

c = sqlite3.connect(DB)
c.row_factory = sqlite3.Row
rows = list(c.execute(
    "select id,resource_id,seq,qtype,stem,analysis from questions where pickable=1 and "
    "(stem like '%（解析版）%' or stem like '%（学生版）%' or stem like '%（原卷版）%' or "
    " stem like '%（教师版）%' or analysis like '%（解析版）%' or analysis like '%（学生版）%')"))
print('候选 %d' % len(rows))

def fix_line(ln):
    """返回 (新行, 状态) 状态: none/clean/drop"""
    m = TAG.search(ln)
    if not m:
        return ln, 'none'
    after = ln[m.end():]
    if IMG.sub('', after).strip():
        return ln, 'drop'          # 句中：正文被切断
    # 句尾：从尾部逐块裁掉标题段（「练习 专题19 电与磁」整块，「2025年江西中考物理试卷」整块）
    before = ln[:m.start()].rstrip()
    tail = after.strip()
    toks = re.split(r'([ \t\u3000\n])', before)
    while toks:
        seg = toks[-1]
        if not seg.strip():
            toks.pop(); continue
        if TITLE.search(seg) and len(seg) <= 20 and not PUNC.search(seg):
            toks.pop()
            if toks: toks.pop()
            continue
        if len(toks) >= 3 and TITLE.search(toks[-3]) and len(seg) <= 14 and not PUNC.search(seg):
            toks.pop(); toks.pop()
            continue
        break
    new = ''.join(toks).rstrip()
    return (new + ((' ' + tail) if tail else '')), 'clean'

plan = []
for r in rows:
    s, a = r['stem'] or '', r['analysis'] or ''
    out_s, st_s = [], 'none'
    for ln in s.split('\n'):
        nl, st = fix_line(ln)
        out_s.append(nl)
        if st != 'none':
            st_s = st if st_s == 'none' else st_s
    if st_s == 'none':
        st_s = 'clean'   # stem 没动，解析动了
    s2 = '\n'.join(out_s)
    out_a = []
    for ln in a.split('\n'):
        nl, st = fix_line(ln)
        out_a.append(nl)
    a2 = '\n'.join(out_a)

    if s2 == s and a2 == a and st_s != 'drop':
        continue
    act = '出池' if st_s == 'drop' else '清洗'
    plan.append((r, s2, a2, act))

from collections import Counter
print('  处置分布：', dict(Counter(p[3] for p in plan)))
for r, s2, a2, act in plan[:4]:
    print('  [%s] #%d 卷%d' % (act, r['id'], r['resource_id']))
    print('    前:', repr((r['stem'] or '')[:110]))
    print('    后:', repr(s2[:110]))

with open(OUT, 'w', encoding='utf-8-sig', newline='') as f:
    w = csv.writer(f)
    w.writerow(['题id', '卷id', 'seq', '处置', '清洗后题干'])
    for r, s2, a2, act in plan:
        w.writerow([r['id'], r['resource_id'], r['seq'], act, s2[:150]])
print('清单 ->', OUT)

if not APPLY:
    print('\ndry-run。加 --apply 执行。')
    c.close(); sys.exit()

n = 0
for r, s2, a2, act in plan:
    if act == '出池':
        c.execute('update questions set pickable=0 where id=?', (r['id'],))
    else:
        c.execute('update questions set stem=?, analysis=? where id=?', (s2, a2, r['id']))
    n += 1
c.commit()
print('已处理 %d 题' % n)
c.close()

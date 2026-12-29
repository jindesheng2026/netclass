# -*- coding: utf-8 -*-
"""第 3 档：清洗 answer 字段的脏数据

四类（互斥计数，按优先级归类）：
  A 带【答案】/【解析】等标记
  B 带题号前缀（1. / 12、/ 3．）
  C 选择题答案不是纯字母（混了解析、整卷串）
  D 超 100 字（解析混进答案）

用法：
  python tools/clean_answers.py            # 只统计 + 抽样
  python tools/clean_answers.py --apply    # 清洗写库（旧值存 CSV 可回滚）
"""
import os
import re
import sys
import csv
import json
import time

ROOT = r'E:\jin\netclass'
sys.path.insert(0, ROOT)
os.chdir(ROOT)

import db

CSV_MAP = os.path.join(ROOT, 'data', 'export', '答案清洗_改动明细.csv')
CSV_PREVIEW = os.path.join(ROOT, 'data', 'export', '答案清洗_预览.csv')

MARK = re.compile(r'【\s*(?:参考)?(?:答案|解答|解析|分析|详解|点评)\s*】|\[\s*(?:参考)?(?:答案|解答|解析)\s*\]')
# 题号前缀必须「不像小数」：顿号/全角点/括号后可跟任意；半角点后必须有空格或直接单个字母
LEAD_NUM = re.compile(r'^\s*(?:第\s*)?\d{1,2}\s*(?:题\s*)?(?:'
                      r'[、．)）](?!\d)\s*'
                      r'|\.\s+(?!\d)'
                      r'|\.\s*(?=[A-Fa-f](?:\s|$))'
                      r')')
TAG = re.compile(r'^\s*(?:答案|解答|参考答案)\s*[:：]\s*')


def classify(q):
    a = (q['answer'] or '').strip()
    t = q['qtype']
    if not a:
        return None
    if MARK.search(a):
        return 'A'
    if LEAD_NUM.match(a) and len(a) > 2:
        return 'B'
    if t in ('choice', 'multi'):
        core = re.sub(r'[\s,，、;；]', '', a).upper()
        if not re.fullmatch(r'[A-F]{1,4}', core) and len(a) <= 200:
            return 'C'
    if len(a) > 100:
        return 'D'
    return None


def clean(q, kind):
    """返回新答案；None 表示没法安全清洗，保持原样"""
    a = (q['answer'] or '').strip()
    t = q['qtype']
    if kind == 'A':
        m = list(MARK.finditer(a))
        if not m:
            return None
        if m[0].start() <= 2:
            # 开头就是【答案】：先剥掉连续的标记，再取到下一个标记之前
            rest = a[m[0].end():]
            while True:
                nxt0 = MARK.match(rest.strip())
                if not nxt0:
                    break
                rest = rest.strip()[nxt0.end():]
            nxt = MARK.search(rest)
            val = rest[:nxt.start()] if nxt else rest
            val = val.strip(' ：:')
            return val if val and val != a else None
        # 标记在中间/结尾：只保留标记前的正文
        return a[:m[0].start()].strip(' ：:。;；') or None
    if kind == 'B':
        s = LEAD_NUM.sub('', a).strip()
        s = TAG.sub('', s).strip(' ：:')
        s = s.lstrip(' 　.．、,，;；:：')
        if not s or s == a or len(s) < 2:
            return None
        # 只剩标点（"； 、"）没意义
        if not re.search(r'[0-9A-Za-z\u4e00-\u9fff]', s):
            return None
        # 去掉题号后还剩别的题号 → 这是整卷答案串（"15. D 16. 诗中…"），只删第一个号没意义
        if re.search(r'(?:^|\s)\d{1,2}\s*[.．、)）]\s*(?!\d)', s):
            return None
        return s
    if kind == 'C':
        # 优先取「答案：X」之后的字母
        m = re.search(r'答案\s*[:：]\s*([A-Fa-f]{1,4})', a)
        if m:
            return m.group(1).upper()
        core = re.sub(r'[\s,，、;；。.]', '', a).upper()
        if re.fullmatch(r'[A-F]{1,4}', core):
            return core
        return None
    if kind == 'D':
        # 只截到解析标记前；标记前若只挂了个介词（"根据分析："），截了就成残句，不动
        BAD_TAIL = re.compile(r'(?:根据|依据|据|由|通过|按照|利用|结合|从|对|如|如图|如右图|见|方法|思路)\s*$')
        for m in (MARK.search(a),
                  re.search(r'(?:解析|分析|详解|解答|点评|点睛|考点|思路)\s*[:：]', a)):
            if not m or m.start() < 2:
                continue
            head = a[:m.start()].strip()
            if not head or BAD_TAIL.search(head):
                continue
            head = head.rstrip(' 　[【(（,，;；:：.')
            if len(head) >= 1:
                return head
        return None
    return None


def main():
    apply_ = '--apply' in sys.argv
    rows = db.qall('SELECT id, resource_id, seq, qtype, answer FROM questions '
                   'WHERE answer IS NOT NULL AND answer<>\'\'')
    print('有答案文本的题', len(rows))
    stat = {}
    samples = {}
    changes = []
    for q in rows:
        k = classify(q)
        if not k:
            continue
        stat[k] = stat.get(k, 0) + 1
        if len(samples.get(k, [])) < 12:
            samples.setdefault(k, []).append(q['answer'][:160])
        nv = clean(q, k)
        if nv and nv != q['answer']:
            changes.append((q['id'], q['resource_id'], q['seq'], q['qtype'], q['answer'], nv, k))
        elif not nv and k == 'A':
            # 全是标记、剥完什么都不剩的（"【答案】【答案】"）→ 清空并取消可判分
            bare = re.sub(r'[【】\[\]\s:：]|答案|解答|解析|分析|详解|点评', '', q['answer'])
            if not bare:
                changes.append((q['id'], q['resource_id'], q['seq'], q['qtype'], q['answer'], '', 'A空'))

    print('\n分类计数：')
    for k in sorted(stat):
        print('  %s %d' % (k, stat[k]))
    print('可安全清洗', len(changes))
    uniq = {}
    for c in changes:
        uniq[c[6]] = uniq.get(c[6], 0) + 1
    for k in sorted(uniq):
        print('  %s 实际可改 %d' % (k, uniq[k]))

    print('\n样例：')
    for k in sorted(samples):
        print('--', k)
        for s in samples[k][:6]:
            print('   ', repr(s))

    print('\n改动样例：')
    for c in changes[:12]:
        print('  %s %r -> %r' % (c[6], c[4][:80], c[5][:80]))

    with open(CSV_PREVIEW, 'w', newline='', encoding='utf-8-sig') as f:
        w = csv.writer(f)
        w.writerow(['类别', '题目id', '资源id', 'seq', '题型', '原答案', '新答案'])
        for c in changes[:3000]:
            w.writerow([c[6], c[0], c[1], c[2], c[3], c[4], c[5]])
    print('\n预览前 3000 条 ->', CSV_PREVIEW)

    if not apply_:
        print('（未写库，加 --apply 执行）')
        return

    t0 = time.time()
    with db.db() as conn:
        for c in changes:
            if c[5] == '':
                conn.execute('UPDATE questions SET answer=\'\', has_answer=0 WHERE id=?', (c[0],))
            else:
                conn.execute('UPDATE questions SET answer=? WHERE id=?', (c[5], c[0]))
    with open(CSV_MAP, 'w', newline='', encoding='utf-8-sig') as f:
        w = csv.writer(f)
        w.writerow(['类别', '题目id', '资源id', 'seq', '题型', '原答案', '新答案'])
        w.writerows(changes)
    print('已写库 %d 条，耗时 %.1fs，旧值 -> %s' % (len(changes), time.time() - t0, CSV_MAP))


if __name__ == '__main__':
    main()

# -*- coding: utf-8 -*-
"""给「配对补配不上的 524 卷」做归因，看是没配套、还是配套在但解析不出来。

分类：
  A1 孤本            同目录除自己外没有其它文件
  A2 无同名配套      同目录有文件，但没有同主干的（删掉括号标注后主干相同）
  A3 命名不合规则    有同主干文件，但文件名不含 教师版/解析版/答案/详解 之类关键词
  A4 有疑似配套但主干不同  同目录有含关键词的文件，但不是同主干
  B1 配套是 .doc     partner 找到了，但配套是 .doc（本库按要求未解析）
  B2 配套解析不出题  partner 找到了，但上次解析只出 ≤2 题
  B3 其它

用法：python tools/diag_unpaired.py
产出：data/配对补_未配上归因.csv、data/配对补_未配上归因.md
"""
import csv
import json
import os
import re
import sys
from collections import Counter, defaultdict

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
os.chdir(ROOT)

import db  # noqa: E402

KW = ('教师', '解析', '答案', '详解', '含答案', '参考答案')
PAIRS = (('（学生版）', '（教师版）'), ('(学生版)', '(教师版)'), ('学生版', '教师版'),
         ('（原卷版）', '（解析版）'), ('(原卷版)', '(解析版)'), ('原卷版', '解析版'))


def partner(path):
    d, fn = os.path.split(path)
    if not os.path.isdir(d):
        return None
    files = os.listdir(d)
    for a, b in PAIRS:
        if a not in fn:
            continue
        cand = fn.replace(a, b)
        if cand in files:
            return os.path.join(d, cand)
        key = re.sub(r'[\s_（）()]', '', cand)
        for f in files:
            if re.sub(r'[\s_（）()]', '', f) == key:
                return os.path.join(d, f)
    return None


def stem_of(fn):
    """删掉扩展名和括号里的版本标注，留下主干"""
    s = os.path.splitext(fn)[0]
    s = re.sub(r'[（(][^）)]*(版|卷|答案|解析|教师|学生|原卷|详解)[^）)]*[）)]', '', s)
    s = re.sub(r'[\s_]', '', s)
    return s


def main():
    rows = list(csv.DictReader(open('data/配对补解析_未配上.csv', encoding='utf-8-sig')))
    stat = Counter()
    cat_detail = defaultdict(list)
    out = []
    for r in rows:
        rid = int(r['rid'])
        res = db.q1("SELECT path, ext, parse_status, question_count FROM resources WHERE id=?", (rid,))
        nq = db.q1("SELECT COUNT(*) c FROM questions WHERE resource_id=? AND answer LIKE '%见解析%' "
                   "AND (analysis IS NULL OR TRIM(analysis)='')", (rid,))['c']
        if not res:
            cat, note, cand = 'X 卷不存在', '', ''
        else:
            p = res['path']
            d, fn = os.path.split(p)
            files = [f for f in os.listdir(d)] if os.path.isdir(d) else []
            others = [f for f in files if f != fn]
            pt = partner(p)
            cand = ''
            if pt:
                ext = os.path.splitext(pt)[1].lower()
                pres = db.q1("SELECT id, question_count, parse_status FROM resources WHERE path=?", (pt,))
                if ext == '.doc':
                    cat = 'B1 配套是 .doc（未解析）'
                elif pres and pres['question_count'] is not None and pres['question_count'] <= 2:
                    cat = 'B2 配套解析不出题（≤2 题）'
                elif not pres:
                    cat = 'B2 配套未入库（解析失败）'
                else:
                    cat = 'B3 配套正常但指纹没对上'
                cand = os.path.basename(pt)
                note = r['why']
            elif not others:
                cat = 'A1 孤本（同目录无其它文件）'
                note = ''
            else:
                base = stem_of(fn)
                same = [f for f in others if stem_of(f) == base]
                kw = [f for f in others if any(k in f for k in KW)]
                if same:
                    cat = 'A3 命名不合规则（有同主干文件）'
                    cand = same[0]
                    note = ';'.join(same[:3])
                elif kw:
                    cat = 'A4 有疑似配套但主干不同'
                    cand = kw[0]
                    note = '同目录关键词文件 %d 个' % len(kw)
                else:
                    cat = 'A2 无同名配套'
                    note = '同目录 %d 个文件' % len(others)
        stat[cat] += 1
        cat_detail[cat].append(nq)
        out.append({'rid': rid, '卷名': r['name'], '分类': cat, '待补题数': nq,
                    '候选配套文件': cand, '说明': note,
                    '原路径': res['path'] if res else ''})

    with open('data/配对补_未配上归因.csv', 'w', encoding='utf-8-sig', newline='') as f:
        w = csv.DictWriter(f, fieldnames=list(out[0].keys()))
        w.writeheader()
        w.writerows(out)

    lines = ['# 配对补「配不上的 524 卷」归因', '',
             '- 生成时间：%s' % __import__('datetime').datetime.now().strftime('%Y-%m-%d %H:%M'),
             '- 总卷数：**%d**，涉及待补题数：**%d**' % (len(out), sum(o['待补题数'] for o in out)), '',
             '| 分类 | 卷数 | 待补题数 | 平均每题数 |', '|---|---|---|---|']
    for k, v in sorted(stat.items(), key=lambda x: -x[1]):
        t = sum(cat_detail[k])
        lines.append('| %s | %d | %d | %.1f |' % (k, v, t, t / max(1, v)))
    lines.append('')
    for k, v in sorted(stat.items(), key=lambda x: -x[1]):
        lines.append('## %s（%d 卷）' % (k, v))
        lines.append('')
        ex = [o for o in out if o['分类'] == k][:8]
        for o in ex:
            lines.append('- `#%d` %s（待补 %d 题）%s' %
                         (o['rid'], o['卷名'][:46], o['待补题数'],
                          ('　候选：' + o['候选配套文件'][:40]) if o['候选配套文件'] else ''))
        lines.append('')
    open('data/配对补_未配上归因.md', 'w', encoding='utf-8').write('\n'.join(lines))

    for k, v in sorted(stat.items(), key=lambda x: -x[1]):
        print('%-30s %4d 卷  %6d 题' % (k, v, sum(cat_detail[k])))
    print('清单 data/配对补_未配上归因.csv / .md')


if __name__ == '__main__':
    main()

# -*- coding: utf-8 -*-
"""扫描：整卷无答案的卷，同目录有没有可配对的答案版/解析版

只读，不写库。用法：python tools/probe_pair_pool.py
输出：可配对张数（按学科/年级）、配对源是否已在库里有答案
"""
import os
import re
import sqlite3
import sys
import collections

ROOT = r'E:\jin\netclass'
os.chdir(ROOT)
sys.path.insert(0, ROOT)

VER = re.compile(r'[（(【\[]?\s*(学生版|教师版|原卷版|解析版|答案版|含答案|无答案|答案|解析|word版|WORD版|'
                 r'精编版|精品解析|扫描版|图片版|可编辑|修订版)\s*[）)】\]]?')
VER2 = re.compile(r'^(精品解析|精品|解析)[:：]')


def key(fn):
    s = os.path.splitext(fn)[0]
    s = VER2.sub('', s)
    s = VER.sub('', s)
    return re.sub(r'[\s_\-—·（）()【】\[\]]', '', s)


def main():
    c = sqlite3.connect('data/app.db', timeout=60)
    c.row_factory = sqlite3.Row
    rows = c.execute("""SELECT * FROM resources
                        WHERE dup_of IS NULL AND parse_status='noanswer'
                          AND COALESCE(answer_count,0)=0 AND question_count>=8
                          AND ext IN ('.doc','.docx','.pdf')""").fetchall()
    print('整卷无答案候选：%d 张' % len(rows))
    # 目录内文件索引：dir -> key -> [files]
    cache = {}
    by_subj = collections.Counter()
    paired = 0
    paired_insrc = 0
    nofile = 0
    pairs = []
    for r in rows:
        p = r['path']
        d, fn = os.path.split(p)
        if not os.path.isdir(d):
            nofile += 1
            continue
        k = key(fn)
        if not k:
            continue
        if d not in cache:
            m = collections.defaultdict(list)
            try:
                for f in os.listdir(d):
                    if os.path.splitext(f)[1].lower() in ('.doc', '.docx', '.pdf'):
                        m[key(f)].append(f)
            except Exception:
                pass
            cache[d] = m
        cands = [f for f in cache[d].get(k, []) if f != fn]
        if not cands:
            continue
        paired += 1
        by_subj[r['subject'] or '?'] += 1
        # 配对文件是否已在库里有答案
        q = c.execute("""SELECT id,name,answer_count,question_count FROM resources
                         WHERE path IN (%s) AND COALESCE(answer_count,0)>0
                         ORDER BY answer_count DESC LIMIT 1""" % ','.join('?' * len(cands)),
                      [os.path.join(d, f) for f in cands]).fetchone()
        if q:
            paired_insrc += 1
            pairs.append((r['id'], r['name'], r['grade'], r['subject'],
                          q['id'], q['name'], q['question_count'], q['answer_count']))
    print('同目录能配到答案版：%d 张（%.0f%%）' % (paired, 100.0 * paired / max(len(rows), 1)))
    print('  其中配对源已在库里且有答案：%d 张' % paired_insrc)
    print('  文件缺失：%d' % nofile)
    print('\n按学科：')
    for s, n in by_subj.most_common(12):
        print('  %-6s %d' % (s, n))
    by_grade = collections.Counter(x[2] for x in pairs)
    print('\n按年级（可配对且有源答案）：')
    for g, n in by_grade.most_common(12):
        print('  %-6s %d' % (g or '?', n))
    out = 'data/export/可配对答案版_清单.csv'
    import csv
    with open(out, 'w', newline='', encoding='utf-8-sig') as f:
        w = csv.writer(f)
        w.writerow(['目标卷id', '目标卷名', '年级', '学科', '源卷id', '源卷名', '源题数', '源答案数'])
        for row in pairs:
            w.writerow(row)
    print('\n清单写到 %s（%d 行）' % (out, len(pairs)))
    c.close()


if __name__ == '__main__':
    main()

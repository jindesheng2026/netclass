# -*- coding: utf-8 -*-
"""退化卷诊断：135→0、95→10 两卷为什么崩"""
import os, sys, re, sqlite3
ROOT = r'E:\jin\netclass'
os.chdir(ROOT); sys.path.insert(0, ROOT)
import parser, textkit, paper_class
c = sqlite3.connect(os.path.join(ROOT, 'data', 'app.db')); c.row_factory = sqlite3.Row
TARGET = ['相交线与平行线 同步试题及答案(33页).doc', '两条直线的位置关系与平行线的判定（讲练）-七年级下册同步讲练（答案版）.pdf']
rows = [dict(r) for r in c.execute("select id,path,name,subject,ext from resources where path like ?", (r'D:\资料库\01 教学资源\初中\七年级\数学%',)) if any(t in r['name'] for t in TARGET)]
for r in rows:
    media = os.path.join(ROOT, 'static', 'media', str(r['id']))
    lines, imgs = textkit.extract_text_lines(r['path'], media, 'g%d' % r['id'])
    cls = paper_class.classify('\n'.join(lines))
    a0 = parser.detect_answer_start(lines)
    raw = parser.parse_lines(list(lines), subject=r['subject'], route=cls)
    merged, nd = parser._merge_paper_dup(list(raw))
    print('\n=== rid=%s %s' % (r['id'], r['name'][:56]))
    print('  文本行 %d | 答案区=%s | cls=%s/%s | 原始题 %d | 合并掉 %d | 剩 %d | 有答案 %d' % (
        len(lines), a0, cls['cls'], cls['sub'], len(raw), nd, len(merged),
        sum(1 for q in merged if q.get('has_answer'))))
    if a0:
        print('  答案区前 3 行:', [x.strip()[:44] for x in lines[a0:a0 + 3]])
    # 题干前 40 字重复情况
    import collections
    keys = collections.Counter(re.sub(r'\s+', '', re.sub(r'【(?:IMG|FIG):[^】]+】', '', parser._strip_src_tag(q.get('stem') or '')))[:40] for q in raw)
    dup_grp = [(k, v) for k, v in keys.items() if v > 1]
    print('  前 40 字相同的组: %d 组，涉及 %d 题' % (len(dup_grp), sum(v for _, v in dup_grp)))
    for k, v in sorted(dup_grp, key=lambda x: -x[1])[:3]:
        print('    %dx %s' % (v, k[:52]))

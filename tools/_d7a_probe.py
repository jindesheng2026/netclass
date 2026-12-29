# -*- coding: utf-8 -*-
"""七上数学目录：先分类 + 抽样看内容，再决定解析口径（不写库）"""
import os, re, sys, json
sys.path.insert(0, r'E:\jin\netclass')
sys.stdout.reconfigure(encoding='utf-8')
import textkit

ROOT = r'D:\资料库\04 待归类\新增初中数学试卷\七上数学'

NONPAPER = re.compile(r'知识梳理|知识清单|知识归纳|考点汇总|考点梳理|讲义|学案|教案|答题卡|思维导图')
ANSWER   = re.compile(r'答案解析|参考答案|答案|解析版|评分标准')
PAPER    = re.compile(r'原卷版|学生版|试卷版')
PAGES    = re.compile(r'[【（(]\s*\d+\s*页\s*[】）)]')


def core(name):
    n = PAGES.sub('', name)
    n = re.sub(r'[（(]\s*(答案解析|参考答案|答案|解析版|解析|评分标准|原卷版|学生版|试卷版)\s*[）)]', '', n)
    n = re.sub(r'[（(]\s*北师大版\s*\d{4}\s*[）)]', '', n)
    n = re.sub(r'[-—_ ]*\d+\s*页', '', n)
    return re.sub(r'\s+', '', n).strip('-_ ')


def kind(name):
    if NONPAPER.search(name):
        return 'nonpaper'
    if PAPER.search(name):
        return 'paper'
    if ANSWER.search(name):
        return 'answer'
    return 'paper'


def main():
    groups = {}
    for r, _d, fs in os.walk(ROOT):
        for f in fs:
            if not f.lower().endswith(('.pdf', '.docx', '.doc')):
                continue
            p = os.path.join(r, f)
            nm = os.path.splitext(f)[0]
            rel = os.path.relpath(p, ROOT)
            groups.setdefault(os.path.dirname(rel), []).append((nm, kind(nm), core(nm), p))
    tot = 0
    for d, fs in sorted(groups.items()):
        print('\n== %s（%d 个）' % (d, len(fs)))
        for nm, k, c, p in sorted(fs):
            tot += 1
            print('   [%-8s] %s' % (k, nm[:70]))
    print('\n合计 %d 个文件' % tot)


if __name__ == '__main__':
    main()

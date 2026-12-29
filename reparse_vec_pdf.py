# -*- coding: utf-8 -*-
"""重解析"公式是矢量图"的试卷 PDF

有些 PDF（多为 WPS/Word 导出，公式用 MathType 转图形）文字层里公式全部缺失，
普通抽取会得到"一元二次方程 的解是（）"这种残句。这里改用 pdf_vec 按字符位置把
矢量块裁成小图插回文本，再把"详解"部分按题号取答案。

用法： python reparse_vec_pdf.py 16933 [--dpi 300]
"""

import argparse
import json
import os
import re
import sys

import pymupdf

import db
import ingest
import parser
import pdf_vec

SPLIT = re.compile(r'[（(]\s*详解\s*[)）]|解析版|答案详解')
QNUM = re.compile(r'^\s*(\d{1,3})\s*[.．、]\s*\S')
ANSW = re.compile(r'【\s*答\s*案\s*】')
EXPL = re.compile(r'【\s*解\s*析\s*】')
POINT = re.compile(r'【\s*踩\s*分\s*点\s*】')


def build_lines(doc, start, end, prefix, media_dir, dpi=300, state=None):
    out = []
    for i in range(start, end):
        try:
            out += pdf_vec.lines_of_page(doc[i], prefix, media_dir, state, dpi=dpi)
        except Exception as e:
            print('  第 %d 页失败：%s' % (i + 1, e))
    return out


OPT_SPLIT = re.compile(r'(?<=[\u4e00-\u9fa5）】]) *([A-D])[.．]')
OPT_LABEL = re.compile(r'([A-D])[.．]')


def split_options(line):
    """把挤在同一行的选项拆成独立行：
    1) "…个B. …" 这种紧跟汉字的；
    2) "70mB．70cm…" 这种 A/B/C/D 连排的（只在四个标号齐全且按序时动手）。"""
    line = OPT_SPLIT.sub(lambda m: '\n' + m.group(1) + '.', line)
    hits = [(m.group(1), m.start()) for m in OPT_LABEL.finditer(line)]
    order = [h for h in hits if h[0] in 'ABCD']
    seq = []
    want = 0
    for letter, pos in order:
        if letter == 'ABCD'[want]:
            seq.append(pos)
            want += 1
            if want == 4:
                break
    if len(seq) == 4:
        parts = []
        prev = 0
        for pos in seq:
            parts.append(line[prev:pos])
            prev = pos
        parts.append(line[prev:])
        line = '\n'.join(p for p in parts if p != '')
    return line


def extract_answers(lines):
    """返回 {题号: (答案, 解析)}；题号必须连续递增，避免把正文里的数字当题号"""
    blocks = []
    cur = None
    last = 0
    for ln in lines:
        m = QNUM.match(ln)
        if m and int(m.group(1)) == last + 1:
            last += 1
            cur = {'no': last, 'lines': [ln]}
            blocks.append(cur)
        elif cur is not None:
            cur['lines'].append(ln)
    out = {}
    for b in blocks:
        text = '\n'.join(b['lines'])
        m = ANSW.search(text)
        if not m:
            continue
        tail = text[m.end():]
        e = EXPL.search(tail)
        ans = (tail[:e.start()] if e else tail).strip()
        ana = ''
        if e:
            rest = tail[e.end():]
            p = POINT.search(rest)
            ana = (rest[:p.start()] if p else rest).strip()
        ans = ans.strip(' ：:')
        if ans:
            out[b['no']] = (ans, ana)
    return out


def clean_qs(qs):
    """去掉孤立代理字符，避免写库时 UnicodeEncodeError"""
    for q in qs:
        for k in ('stem', 'answer', 'analysis'):
            q[k] = pdf_vec.clean(q.get(k) or '')
        q['options'] = [pdf_vec.clean(o) for o in (q.get('options') or [])]
        q['points'] = [pdf_vec.clean(p) for p in (q.get('points') or [])]
    return qs


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('rid', type=int)
    ap.add_argument('--dpi', type=int, default=300)
    a = ap.parse_args()

    res = db.q1('SELECT * FROM resources WHERE id=?', (a.rid,))
    if not res:
        print('没有这份资料')
        return
    path = res['path']
    media = os.path.join('data', 'media', str(a.rid))
    os.makedirs(media, exist_ok=True)
    prefix = 'v%d' % a.rid

    doc = pymupdf.open(path)
    split = doc.page_count
    for i in range(doc.page_count):
        if SPLIT.search(doc[i].get_text('text') or ''):
            split = i
            break
    print('共 %d 页，试卷 %d 页，详解 %d 页' % (doc.page_count, split, doc.page_count - split))

    state = [0]
    lines = build_lines(doc, 0, split, prefix, media, a.dpi, state)
    src = []
    for ln in lines:
        src += split_options(ln).split('\n')
    qs = parser.parse_lines(src, res['unit'] or '', res['subject'] or '数学')
    print('切出题目 %d 道' % len(qs))

    if split < doc.page_count:
        alines = build_lines(doc, split, doc.page_count, prefix, media, a.dpi, state)
        ans = extract_answers(alines)
        print('详解里取到答案 %d 条' % len(ans))
        filled = 0
        for q in qs:
            got = ans.get(q['seq'])
            if not got:
                continue
            if not (q.get('answer') or '').strip():
                q['answer'] = got[0]
                filled += 1
            if not (q.get('analysis') or '').strip() and got[1]:
                q['analysis'] = got[1]
        print('回填答案 %d 道' % filled)

    qs = clean_qs(qs)
    n_ans = sum(1 for q in qs if (q.get('answer') or '').strip())
    for q in qs:
        q['has_answer'] = 1 if (q.get('answer') or '').strip() else 0
    quality = round(100.0 * n_ans / max(1, len(qs)))
    msg = '题目 %d，有答案 %d，矢量公式补图，图片 %d 张' % (len(qs), n_ans, state[0])
    ingest.save_questions(a.rid, qs, 'parsed' if n_ans else 'noanswer', msg,
                          quality=quality, difficulty=ingest._difficulty(res['name']))
    print(msg)


if __name__ == '__main__':
    main()

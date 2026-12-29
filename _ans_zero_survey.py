# -*- coding: utf-8 -*-
"""0 答案卷（卷名含 答案/解析/评分标准）成因普查：纯答案文件 / 试卷含答案未抽出 / 扫描件。"""
import collections
import csv
import os
import re
import sqlite3
import sys
import zipfile

DB = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'data', 'app.db')
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'data', 'export', '_ans_zero_survey.csv')

Q_MARK = re.compile(u"[一二三四五]、|选择题|填空题|解答题|判断题|计算题|简答题|作图题|实验题")
A_MARK = re.compile(u"参考答案|答案与解析|答案解析|答案及解析|评分标准|答案部分|【答案】")


def txt_pdf(p):
    import pymupdf
    d = pymupdf.open(p)
    t = "".join(pg.get_text() for pg in d)
    n = d.page_count
    d.close()
    return t, n


def txt_docx(p):
    with zipfile.ZipFile(p) as z:
        xml = z.read('word/document.xml').decode('utf-8', 'ignore')
    xml = re.sub(r'</w:p>', '\n', xml)
    t = re.sub(r'<[^>]+>', '', xml)
    return t, 0


def main():
    c = sqlite3.connect(DB)
    c.row_factory = sqlite3.Row
    rows = c.execute("""SELECT id,name,path,ext,question_count FROM resources
        WHERE answer_count=0 AND (name LIKE '%答案%' OR name LIKE '%解析%' OR name LIKE '%评分%')
          AND question_count>0""").fetchall()
    print("候选 %d 卷" % len(rows))
    out = []
    fails = 0
    for r in rows:
        p = r['path'] or ''
        ext = (r['ext'] or '').lower()
        if not p or not os.path.exists(p):
            out.append((r['id'], r['name'], 'missing', '', '', ''))
            fails += 1
            continue
        try:
            if ext == '.pdf':
                t, n = txt_pdf(p)
            elif ext == '.docx':
                t, n = txt_docx(p)
            else:
                out.append((r['id'], r['name'], 'need_doc', '', '', ''))
                continue
        except Exception:
            out.append((r['id'], r['name'], 'readfail', '', '', ''))
            fails += 1
            continue
        L = len(re.sub(r'\s', '', t))
        per = (L / n) if n else None
        qm = bool(Q_MARK.search(t))
        am = bool(A_MARK.search(t))
        if n and per is not None and per < 120:
            k = 'scanned'          # 文本层太薄：扫描/图片版
        elif qm and am:
            k = 'paper_ans'        # 有题区又有答案标记：答案区没抽出来
        elif qm:
            k = 'paper_noans'      # 题区在、整卷找不到答案字样：文件本身没答案
        elif am:
            k = 'ans_only'         # 只有答案：答案单独文件
        else:
            k = 'other'
        out.append((r['id'], r['name'], k, n, L, r['question_count']))
    with open(OUT, 'w', newline='', encoding='utf-8-sig') as f:
        w = csv.writer(f)
        w.writerow([u'卷ID', u'卷名', u'成因', u'页数', u'字数', u'题库数'])
        for x in out:
            w.writerow(x)
    cnt = collections.Counter(x[2] for x in out)
    print("成因分布:", dict(cnt))
    print("失败/缺文件", fails)
    print("明细 ->", OUT)


if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    main()

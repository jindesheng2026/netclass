# -*- coding: utf-8 -*-
"""算式切片器：从口算/计算训练卷里按算式抽题（不依赖题号排版）
适用：.docx（含表格单元格）、.pdf（文字层）、.doc（先用 Word 转 docx）
用法: python tools\calc_slicer.py [--run] [--limit N] [--id 123,456]
默认干跑只报告；--run 写库（走 ingest.save_questions，pickable 自动按规则算）
"""
import os, re, sys, json, time, shutil, tempfile
from fractions import Fraction

sys.path.insert(0, r'E:\jin\netclass')
os.chdir(r'E:\jin\netclass')
import db

DB = os.path.join(r'E:\jin\netclass', 'data', 'app.db')
RUN = '--run' in sys.argv
LIMIT = None
IDS = None
if '--limit' in sys.argv:
    LIMIT = int(sys.argv[sys.argv.index('--limit') + 1])
if '--id' in sys.argv:
    IDS = [int(x) for x in sys.argv[sys.argv.index('--id') + 1].split(',')]

EXPR = re.compile(r'((?:\d+(?:\.\d+)?\s*[+\-×÷*xX]\s*)+\d+(?:\.\d+)?)\s*=')
FULL = str.maketrans({'＋': '+', '－': '-', '−': '-', '＝': '=', '×': '*', '÷': '/',
                      '．': '.', '／': '/', '　': ' '})


def _docx_lines(path):
    from docx import Document
    d = Document(path)
    out = [p.text for p in d.paragraphs]
    def walk(tables):
        for t in tables:
            for row in t.rows:
                for cell in row.cells:
                    out.append(cell.text)
                    if cell.tables:
                        walk(cell.tables)
    walk(d.tables)
    return out


def _pdf_lines(path):
    import fitz
    out = []
    with fitz.open(path) as doc:
        for page in doc:
            out.extend(page.get_text('text').split('\n'))
    return out


def _doc_lines(path):
    """老 .doc：用本机 Word 转 docx 到临时目录再读"""
    import win32com.client as win32
    tmp = tempfile.mkdtemp(prefix='calcsl_')
    dst = os.path.join(tmp, 'conv.docx')
    word = win32.gencache.EnsureDispatch('Word.Application')
    word.Visible = False
    word.DisplayAlerts = 0
    try:
        doc = word.Documents.Open(os.path.abspath(path), ReadOnly=True, AddToRecentFiles=False)
        doc.SaveAs2(dst, FileFormat=16)
        doc.Close(False)
    finally:
        try:
            word.Quit()
        except Exception:
            pass
    try:
        return _docx_lines(dst)
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def extract_lines(path, ext):
    ext = (ext or '').lower()
    if ext == '.docx':
        return _docx_lines(path)
    if ext == '.pdf':
        return _pdf_lines(path)
    if ext == '.doc':
        return _doc_lines(path)
    return []


def compute(expr):
    s = re.sub(r'\s+', '', expr).translate(FULL)
    toks = re.findall(r'\d+(?:\.\d+)?|[+\-*/]', s)
    if not toks or len(toks) < 3:
        return None
    try:
        # 先算乘除，再算加减（不能左到右一把梭，13+3×4 必须等于 25）
        vals, ops = [Fraction(toks[0])], []
        i = 1
        while i + 1 < len(toks) + 1 and i + 1 <= len(toks):
            op, num = toks[i], Fraction(toks[i + 1])
            if op in ('*', '/'):
                if op == '/' and num == 0:
                    return None
                vals[-1] = vals[-1] * num if op == '*' else vals[-1] / num
            elif op in ('+', '-'):
                ops.append(op)
                vals.append(num)
            else:
                return None
            i += 2
        val = vals[0]
        for op, v in zip(ops, vals[1:]):
            val = val + v if op == '+' else val - v
    except Exception:
        return None
    if val.denominator == 1:
        return str(val.numerator)
    # 有限小数转小数，否则保留分数
    d = val.denominator
    for p in (2, 5):
        while d % p == 0:
            d //= p
    if d == 1:
        return ('%.6f' % float(val)).rstrip('0').rstrip('.')
    return '%d/%d' % (val.numerator, val.denominator)


def slice_questions(lines):
    qs, seen = [], set()
    for raw in lines:
        ln = (raw or '').translate(FULL)
        for m in EXPR.finditer(ln):
            expr = re.sub(r'\s+', '', m.group(1))
            if len(expr) > 40 or expr in seen:
                continue
            ans = compute(expr)
            if ans is None:
                continue
            seen.add(expr)
            qs.append({'seq': 0, 'qtype': 'solve', 'stem': '计算：%s＝' % expr,
                       'options': [], 'answer': ans, 'analysis': '', 'points': [],
                       'score': 0, 'images': [], 'has_answer': 1})
    for i, q in enumerate(qs, 1):
        q['seq'] = i
    return qs


def main():
    rows = db.qall("""SELECT id,name,ext,path,stage,grade,subject FROM resources
        WHERE is_calc=1 AND COALESCE(question_count,0)=0
          AND parse_status IN ('failed','scanned') AND COALESCE(dup_of,'')=''
        ORDER BY CASE ext WHEN '.docx' THEN 0 WHEN '.pdf' THEN 1 ELSE 2 END, id""")
    if '--redo' in sys.argv:
        rows = db.qall("""SELECT DISTINCT r.id,r.name,r.ext,r.path,r.stage,r.grade,r.subject FROM resources r
            JOIN questions q ON q.resource_id=r.id
            WHERE r.is_calc=1 AND q.stem LIKE '计算：%' ORDER BY r.id""")
    if IDS:
        rows = [r for r in rows if r['id'] in IDS]
    if LIMIT:
        rows = rows[:LIMIT]
    print('待切片', len(rows), flush=True)
    tot_q = tot_ok = 0
    fps = {}
    for r in rows:
        t0 = time.time()
        try:
            lines = extract_lines(r['path'], r['ext'])
        except Exception as e:
            print(r['id'], r['ext'], '抽取失败', str(e)[:80], flush=True)
            continue
        qs = slice_questions(lines)
        tot_q += len(qs)
        good = len(qs) >= 3
        if good:
            tot_ok += 1
        # 同内容不同文件名：算式集合完全一致就认重复卷，避免同一批题进池两遍
        fp = hash(tuple(sorted(q['stem'] for q in qs))) if qs else None
        dup = fps.get(fp) if fp else None
        if dup:
            print('%s %s 行数=%d 算式题=%d 与 %s 内容重复，记 dup' % (r['id'], r['ext'], len(lines), len(qs), dup), flush=True)
            if RUN:
                db.execute('UPDATE resources SET dup_of=?, parse_msg=? WHERE id=?', (dup, '与资源%s算式完全相同' % dup, r['id']))
            continue
        if fp:
            fps[fp] = r['id']
        print('%s %s 行数=%d 算式题=%d %s %.1fs' % (r['id'], r['ext'], len(lines), len(qs),
              '√' if good else '×', time.time() - t0), flush=True)
        if RUN and good:
            import ingest
            ingest.save_questions(r['id'], qs, 'parsed', '算式切片 %d 题' % len(qs), 0,
                                  '易' if len(qs) > 60 else '中')
    print('合计：可回收卷 %d / %d，题 %d' % (tot_ok, len(rows), tot_q), flush=True)


if __name__ == '__main__':
    main()

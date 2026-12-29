# -*- coding: utf-8 -*-
"""文本抽取：docx（含公式、图片）、doc（Word 转换）、pdf"""
import os
import re
import io
import unicodedata
import hashlib
import shutil
import collections

from docx import Document
from docx.oxml.ns import qn

M_NS = 'http://schemas.openxmlformats.org/officeDocument/2006/math'
MC_NS = 'http://schemas.openxmlformats.org/markup-compatibility/2006'


def _tag(el):
    return el.tag.split('}')[-1] if isinstance(el.tag, str) else ''


def _is_math(el):
    return el.tag == '{%s}oMath' % M_NS or el.tag == '{%s}oMathPara' % M_NS


# ---------------- 公式线性化 ----------------------------
def _lin_math(el, depth=0):
    if depth > 8:
        return ''
    tag = _tag(el)
    if tag == 't':
        return el.text or ''
    if tag == 'f':
        num = ''.join(_lin_math(c, depth + 1) for c in el if _tag(c) == 'num')
        den = ''.join(_lin_math(c, depth + 1) for c in el if _tag(c) == 'den')
        return '(%s)/(%s)' % (num.strip(), den.strip())
    if tag in ('sSup', 'sSub', 'sSubSup'):
        base = ''.join(_lin_math(c, depth + 1) for c in el if _tag(c) in ('e', 'sSubSup') and _tag(c) == 'e')
        sup = ''.join(_lin_math(c, depth + 1) for c in el if _tag(c) == 'sup')
        sub = ''.join(_lin_math(c, depth + 1) for c in el if _tag(c) == 'sub')
        s = base.strip()
        if sub:
            s += '_' + sub.strip()
        if sup:
            s += '^' + sup.strip()
        return s
    if tag == 'rad':
        inner = ''.join(_lin_math(c, depth + 1) for c in el if _tag(c) == 'e')
        return '√(%s)' % inner.strip()
    if tag == 'nary':
        chr_ = (el.get('{%s}chr' % M_NS) or '∫')
        sub = ''.join(_lin_math(c, depth + 1) for c in el if _tag(c) == 'sub')
        sup = ''.join(_lin_math(c, depth + 1) for c in el if _tag(c) == 'sup')
        body = ''.join(_lin_math(c, depth + 1) for c in el if _tag(c) == 'e')
        s = chr_
        if sub.strip():
            s += '_' + sub.strip()
        if sup.strip():
            s += '^' + sup.strip()
        return s + ' ' + body.strip()
    if tag == 'limLow':
        base = ''.join(_lin_math(c, depth + 1) for c in el if _tag(c) == 'e')
        lim = ''.join(_lin_math(c, depth + 1) for c in el if _tag(c) == 'lim')
        return '%s_(%s)' % (base.strip(), lim.strip())
    if tag == 'limUpp':
        base = ''.join(_lin_math(c, depth + 1) for c in el if _tag(c) == 'e')
        lim = ''.join(_lin_math(c, depth + 1) for c in el if _tag(c) == 'lim')
        return '%s^(%s)' % (base.strip(), lim.strip())
    if tag == 'm':
        rows = []
        for tr in el:
            if _tag(tr) != 'mr':
                continue
            rows.append(' '.join(''.join(_lin_math(c, depth + 1) for c in mr if _tag(mr) == 'e').strip()
                                 for mr in tr if _tag(mr) == 'e'))
        if rows:
            return '(' + ' ; '.join(rows) + ')'
        return ''
    if tag == 'eqArr':
        rows = [''.join(_lin_math(c, depth + 1) for c in e).strip() for e in el if _tag(e) == 'e']
        return ' ; '.join(r for r in rows if r)
    if tag == 'd':
        inner = ''.join(_lin_math(c, depth + 1) for c in el if _tag(c) == 'e')
        return '(%s)' % inner.strip()
    if tag == 'fName':
        return ''
    return ''.join(_lin_math(c, depth + 1) for c in el)


# ---------------- docx ----------------
def _save_part(doc, rid, media_dir, prefix, state):
    try:
        part = doc.part.related_parts[rid]
    except Exception:
        return None
    ext = os.path.splitext(part.partname)[1].lower() or '.png'
    if ext not in ('.png', '.jpg', '.jpeg', '.gif', '.bmp', '.emf', '.wmf', '.tiff'):
        ext = '.png'
    state['n'] += 1
    fn = '%s_%03d%s' % (prefix, state['n'], ext)
    if not media_dir:
        # 只要文本时（例如读答案卷）不落盘，省掉大量图片写盘
        state['images'].append(fn)
        return fn
    fp = os.path.join(media_dir, fn)
    try:
        with open(fp, 'wb') as f:
            f.write(part.blob)
    except Exception:
        return None
    state['images'].append(fn)
    return fn


# 字符格式的上标/下标（Word 的 vertAlign），抽取时不能丢 —— 丢了 5²x 就成 52x（规则 §69）
_SUP = {'0': '\u2070', '1': '\u00b9', '2': '\u00b2', '3': '\u00b3', '4': '\u2074',
        '5': '\u2075', '6': '\u2076', '7': '\u2077', '8': '\u2078', '9': '\u2079',
        '+': '\u207a', '-': '\u207b', '=': '\u207c', '(': '\u207d', ')': '\u207e',
        'n': '\u207f', 'i': '\u2071'}
_SUB = {'0': '\u2080', '1': '\u2081', '2': '\u2082', '3': '\u2083', '4': '\u2084',
        '5': '\u2085', '6': '\u2086', '7': '\u2087', '8': '\u2088', '9': '\u2089',
        '+': '\u208a', '-': '\u208b', '=': '\u208c', '(': '\u208d', ')': '\u208e',
        'a': '\u2090', 'x': '\u2093', 'n': '\u2099'}


def _vert_align(run_el):
    rpr = run_el.find(qn('w:rPr'))
    if rpr is None:
        return None
    va = rpr.find(qn('w:vertAlign'))
    if va is None:
        return None
    v = (va.get(qn('w:val')) or '').lower()
    return v if v in ('superscript', 'subscript') else None


def _to_script(s, kind):
    """整个 run 一起转：只要有一个字没映射就整串不动，避免半转成残缺串"""
    if not s or '\n' in s or '【IMG' in s:
        return s
    mp = _SUP if kind == 'superscript' else _SUB
    if all(c in mp or c.isspace() for c in s):
        return ''.join(mp.get(c, c) for c in s)
    return s


def _walk(el, out, ctx):
    tag = el.tag
    if isinstance(tag, str) and tag.startswith('{%s}' % MC_NS):
        if _tag(el) == 'Fallback':
            return
    if _is_math(el):
        txt = _lin_math(el).strip()
        if txt:
            out.append(' ' + txt + ' ')
        return
    local = _tag(el)
    if local == 'r':
        va = _vert_align(el)
        buf = []
        for child in el:
            _walk(child, buf, ctx)
        s = ''.join(buf)
        out.append(_to_script(s, va) if va else s)
        return
    if local == 't' and el.tag == qn('w:t'):
        out.append(el.text or '')
        return
    if local == 'tab':
        out.append('    ')
        return
    if local in ('br', 'cr'):
        out.append('\n')
        return
    if local == 'blip':
        rid = el.get(qn('r:embed')) or el.get(qn('r:link'))
        fn = _save_part(ctx['doc'], rid, ctx['media'], ctx['prefix'], ctx['state']) if rid else None
        if fn:
            out.append(' 【IMG:%s】 ' % fn)
        return
    if local == 'imagedata':
        rid = el.get(qn('r:id'))
        fn = _save_part(ctx['doc'], rid, ctx['media'], ctx['prefix'], ctx['state']) if rid else None
        if fn:
            out.append(' 【IMG:%s】 ' % fn)
        return
    for child in el:
        _walk(child, out, ctx)


def _para_text(p, ctx):
    out = []
    _walk(p, out, ctx)
    s = ''.join(out)
    s = re.sub(r'[ \t\u3000]{2,}', '  ', s)
    return s.strip()


def extract_docx(path, media_dir=None, prefix='r'):
    doc = Document(path)
    state = {'n': 0, 'images': []}
    ctx = {'doc': doc, 'media': media_dir or '', 'prefix': prefix, 'state': state}
    lines = []
    body = doc.element.body
    for child in body.iterchildren():
        local = _tag(child)
        if local == 'p':
            lines.append(_para_text(child, ctx))
        elif local == 'tbl':
            for tr in child.findall(qn('w:tr')):
                cells = []
                for tc in tr.findall(qn('w:tc')):
                    buf = []
                    for p in tc.findall(qn('w:p')):
                        buf.append(_para_text(p, ctx))
                    cells.append(' '.join(x for x in buf if x).strip())
                if any(cells):
                    lines.append(' | '.join(cells))
    return lines, state['images']


# ---------------- doc ----------------
_WORD = {'app': None}


def _word_app():
    """复用同一个 Word 实例，避免每份 .doc 都启动一次 Word（10s -> 1~2s）"""
    import pythoncom
    import win32com.client
    app = _WORD.get('app')
    if app is not None:
        try:
            app.Visible = False
            return app
        except Exception:
            _WORD['app'] = None
    pythoncom.CoInitialize()
    # 本机 Office 实际是 WPS（Word.Application 会被劫持到 Kingsoft WPS 上，
    # SaveAs2 报「文档保存失败 3011」）；显式按 WPS 的 ProgID 连接成功率最高
    app = None
    for prog in ('KWPS.Application', 'Word.Application', 'WPS.Application'):
        try:
            app = win32com.client.DispatchEx(prog)
            break
        except Exception:
            continue
    if app is None:
        raise RuntimeError('没有可用的 Word/WPS 实例')
    try:
        app.Visible = False
        app.DisplayAlerts = 0
    except Exception:
        pass
    _WORD['app'] = app
    return app


def close_word():
    app = _WORD.pop('app', None)
    if app is None:
        return
    try:
        app.Quit()
    except Exception:
        pass


def convert_doc(src, cache_dir):
    """用本机 Word/WPS 把 .doc 转成 .docx，返回新路径。
    WPS 不认 NoEncodingDialog 这类 Word 专属参数，一给就报「文档保存失败 3011」，
    所以逐级降参重试：完整参数 → 最小参数 → 换 Source 拷贝。"""
    os.makedirs(cache_dir, exist_ok=True)
    key = hashlib.md5((src + str(os.path.getmtime(src))).encode('utf8')).hexdigest()[:12]
    # WPS 的 SaveAs 只认绝对路径，相对路径一律报「文档保存失败 3011」
    dst = os.path.abspath(os.path.join(cache_dir, key + '.docx'))
    if os.path.exists(dst) and os.path.getsize(dst) > 0:
        return dst
    attempts = [
        dict(ReadOnly=True, AddToRecentFiles=False, ConfirmConversions=False, NoEncodingDialog=True),
        dict(ReadOnly=True, AddToRecentFiles=False, ConfirmConversions=False),
        dict(ReadOnly=True),
    ]
    last = None
    for i, kw in enumerate(attempts):
        doc = None
        try:
            word = _word_app()
            doc = word.Documents.Open(src, **kw)
            doc.SaveAs2(dst, FileFormat=16)
            last = None
            break
        except Exception as e:
            last = e
            # 换个干净实例再试（WPS 第一次连接常带残留状态）
            try:
                if doc is not None:
                    doc.Close(False)
            except Exception:
                pass
            if i == 0:
                close_word()
    if last is not None:
        raise last
    return dst


def extract_doc(path, media_dir=None, prefix='r', cache_dir=None):
    from config import CACHE_DIR
    docx = convert_doc(path, cache_dir or CACHE_DIR)
    if not os.path.exists(docx):
        raise RuntimeError('doc 转换失败')
    return extract_docx(docx, media_dir, prefix)


# ---------------- pdf ----------------
def _cluster_rects(rects, gap=8):
    """把相邻的矢量图元合并成图块（含边框、曲线、短线的示意图）"""
    boxes = [list(r) for r in rects]
    merged = True
    while merged:
        merged = False
        out = []
        while boxes:
            a = boxes.pop()
            i = 0
            while i < len(boxes):
                b = boxes[i]
                if not (a[2] + gap < b[0] or b[2] + gap < a[0] or a[3] + gap < b[1] or b[3] + gap < a[1]):
                    a = [min(a[0], b[0]), min(a[1], b[1]), max(a[2], b[2]), max(a[3], b[3])]
                    boxes.pop(i)
                    merged = True
                else:
                    i += 1
            out.append(a)
        boxes = out
    return boxes


def _page_figure_rects(page, page_w, page_h):
    """一页上的图块：位图 bbox + 矢量图元聚簇，去掉页眉页脚、表格横线、小符号

    D161：坐标一律按 pymupdf 的 page.rect（cropbox，真正可见区）处理。
    mediabox 比 cropbox 大的 PDF（A3 版心装 A4 内容）里，get_drawings 会枚举到
    cropbox 外的版面残留，聚簇后形成 x 落在可见区之外的框；按旧逻辑直接拿去
    clip 会得到宽 0 的矩形，pymupdf 抛 FzErrorArgument 并留下 0 字节的图。
    这里先把每个框裁进可见区，裁完不够大就丢，从源头断掉。
    """
    vis = page.rect
    vw, vh = vis.width, vis.height
    rects = []
    try:
        for info in page.get_image_info():
            b = info.get('bbox')
            if b:
                rects.append(list(b))
    except Exception:
        pass
    try:
        for d in page.get_drawings():
            r = d.get('rect')
            if r:
                rects.append([r.x0, r.y0, r.x1, r.y1])
    except Exception:
        pass
    keep = []
    for x0, y0, x1, y1 in rects:
        x0, y0 = max(x0, vis.x0), max(y0, vis.y0)
        x1, y1 = min(x1, vis.x1), min(y1, vis.y1)
        w, h = x1 - x0, y1 - y0
        if w < 18 or h < 14:
            continue                      # 分数线、根号、小符号；裁完不够大的版面残留
        ty0, ty1 = y0 - vis.y0, y1 - vis.y0
        if ty1 < 26 or ty0 > vh - 24:
            continue                      # 页眉页脚
        if h < 9 and w > vw * 0.55:
            continue                      # 整页横线
        if w * h < 700:
            continue
        keep.append([x0, y0, x1, y1])
    boxes = _cluster_rects(keep)
    # 去掉仍是「一条长横线/竖线」的组合，以及包住整页的框
    clean = []
    for x0, y0, x1, y1 in boxes:
        x0, y0 = max(x0, vis.x0), max(y0, vis.y0)
        x1, y1 = min(x1, vis.x1), min(y1, vis.y1)
        w, h = x1 - x0, y1 - y0
        if w < 18 or h < 14:
            continue
        if h < 12 and w > vw * 0.5:
            continue
        if w > vw * 0.92 and h > vh * 0.92:
            continue
        clean.append([x0, y0, x1, y1])
    return clean


def _pua_map():
    """PDF 里来自 Symbol / 数学字体的私用区字符 → 可读符号（2025 各省中考解析版高频）"""
    m = {}
    # 0x20–0x7E 段：多数与 ASCII 同形
    for code in range(0x20, 0x7F):
        m[0xF000 + code] = chr(code)
    m.update({
        0xF051: '∵', 0xF056: '△', 0xF05C: '∴', 0xF05E: '⊥', 0xF061: 'α',
        0xF065: '⊙', 0xF069: 'ι', 0xF06C: 'λ', 0xF070: 'π', 0xF071: 'θ',
        # 花括号/大括号分段（方程组、不等式组）
        0xF0EC: '{', 0xF0ED: '', 0xF0EE: '', 0xF0EF: '',
        0xF0E6: '(', 0xF0E7: '(', 0xF0F6: ')', 0xF0F7: ')',
        0xF0A2: '′', 0xF0A3: '≤', 0xF0B0: '°', 0xF0B1: '±', 0xF0B3: '≥',
        0xF0B4: '×', 0xF0B8: '÷', 0xF0B9: '≠', 0xF0BB: '≈', 0xF0D0: '∠',
        0xF0D6: '√', 0xF0D7: '×', 0xF0A5: '∞', 0xF0AE: '→', 0xF0AC: '←',
        0xF0C4: '', 0xF075: '', 0xF072: '',
    })
    return m


_PUA = _pua_map()
_HF_RE = re.compile(r'(微信公众号[：:][^\s，。；、]*|第\s*\d+\s*页[^\n]{0,6}|共\s*\d+\s*页|^[—\-]\s*\d+\s*[—\-]$|^\d+\s*/\s*\d+$'
                    r'|^20\d\d\s*年.{0,12}中考(?:数学|物理|化学|生物|语文|英语|道法|道德与法治|历史|地理|科学)[^\n]{0,10}$'
                    r'|^\s*页\s*$|^.{0,8}中考(?:数学|物理|化学|生物|语文|英语|道法|道德与法治|历史|地理|科学)试卷[（(](?:解析|学生|教师)版[）)]$)')


_FUNC_RE = re.compile(
    r'(?<![A-Za-z])(?:s\s*i\s*n|c\s*o\s*s|t\s*a\s*n|c\s*o\s*t|s\s*e\s*c|c\s*s\s*c|'
    r'l\s*o\s*g|l\s*n|l\s*i\s*m)(?![A-Za-z])')
_FUNC_OK = {'sin', 'cos', 'tan', 'cot', 'sec', 'csc', 'log', 'ln', 'lim'}


def _fix_func_names(s):
    u"""cmap 补字后字母间隙被当词间隔，sin/cos/tan 会被拼成 `s i n`。
    只合并白名单函数名，避免动正常英文词间空格。"""
    if not s or u' ' not in s:
        return s

    def rep(m):
        t = re.sub(r'\s+', '', m.group(0))
        return t if t in _FUNC_OK else m.group(0)
    return _FUNC_RE.sub(rep, s)


_OPT_SUP_RE = re.compile(u'([（(][A-D][）)])([⁰¹²³⁴⁵⁶⁷⁸⁹]{1,2})')
_SUP_BACK = {ord(a): b for a, b in zip(u'⁰¹²³⁴⁵⁶⁷⁸⁹', u'0123456789')}


def _fix_symbols(s):
    if not s:
        return s
    out = []
    for ch in s:
        code = ord(ch)
        if 0xE000 <= code <= 0xF8FF:
            out.append(_PUA.get(code, ''))
        else:
            out.append(ch)
    s = ''.join(out)
    s = _HF_RE.sub('', s)
    # 选项编号（A）（B）后面的数字不可能是上标：doc/docx 里选项值的小字号数字
    # 曾被上下标判据误转（（B）³个 ← 3个），这里无条件还原。
    s = _OPT_SUP_RE.sub(lambda m: m.group(1) + m.group(2).translate(_SUP_BACK), s)
    return re.sub(r'[ \t\u3000]{2,}', ' ', s).strip()


# D220：Symbol 字体把 0xA3/0xB9 等 Latin-1 码位当作 ≤ / ≠ 等符号，pdfplumber 读出来就是 £ / ¹。
# 只有整页该类字符全部出自 Symbol 字体时才改，混排页（真有英镑、上标 -1）不动。
_SYM_LATIN = {'\u00b9': '≠', '\u00a3': '≤', '\u00a5': '≥', '\u00b8': '÷'}


def _page_sym_map(page):
    stat = {ch: [0, 0] for ch in _SYM_LATIN}
    for c in page.chars:
        t = c.get('text') or ''
        if t in stat:
            fn = (c.get('fontname') or '').replace(' ', '').lower()
            fn = re.sub(r'^[a-z]{6}\+', '', fn)      # pdfplumber 带子集前缀 'FAAAEC+SymbolMT'
            stat[t][0 if fn.startswith('symbol') else 1] += 1
    return {ch: _SYM_LATIN[ch] for ch, (sym, oth) in stat.items() if sym and not oth}


_SUB_MAP = str.maketrans('0123456789+-=()', '₀₁₂₃₄₅₆₇₈₉₊₋₌₍₎')
_SUP_MAP = str.maketrans('0123456789+-=()', '⁰¹²³⁴⁵⁶⁷⁸⁹⁺⁻⁼⁽⁾')


_SCR_DIG = set(u'0123456789')
_SCR_CH = set(u'0123456789abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ'
              u'𝑥𝑦𝑧𝑎𝑏𝑐𝑑𝑒𝑓𝑔𝑖𝑗𝑘𝑚𝑛𝑜𝑝𝑞𝑟𝑠𝑡𝑢𝑣𝑤'
              u'αβγδεζηθικλμνξοπρστυφχψω+−-=')


def script_mark_page(page):
    u"""行内上下标标记：把「字号明显偏小（0.50–0.86 倍正文）+ 垂直偏移 0.15–0.60 字高 +
    紧贴前一正文字符（间隙 ≤0.35 字高）」的字符转成 Unicode 上标/下标。

    只做这一级（A 级）。实测这级的判定在数学/物理 PDF 上全部正确，且因上移上限取 0.60
    字高，分数分子（上移约 0.7–0.8 字高）不会被误吞。同字号只抬基线的上标（B 级）
    误判率高（会把「=1」的 1 转成 ¹），不做。
    与 `_rows_subsup`（整行按字号二分、重排归位，用于化学式）互补且幂等。
    """
    chars = [c for c in page.chars if (c.get('text') or '').strip()]
    if len(chars) < 8:
        return 0
    body = collections.Counter(round(c['size'], 1) for c in chars).most_common(1)[0][0]
    if body <= 0:
        return 0
    # 按行分组（top 容差 0.45 字高）
    chars.sort(key=lambda c: (round(c['top'] / (body * 0.45)), c['x0']))
    lines = []
    for c in chars:
        if lines and abs(c['top'] - lines[-1][0]['top']) <= body * 0.45:
            lines[-1].append(c)
        else:
            lines.append([c])
    n = 0
    for ln in lines:
        ln.sort(key=lambda c: c['x0'])
        big = [c for c in ln if c['size'] >= body * 0.86]
        if not big or len(big) < 2:
            continue
        base = max(c['bottom'] for c in big)
        for i, c in enumerate(ln):
            if i == 0:
                continue
            if not (0.50 * body <= c['size'] <= 0.86 * body):
                continue
            if (c.get('text') or '') not in _SCR_CH:
                continue
            prv = ln[i - 1]
            gap = c['x0'] - prv['x1']
            if not (-1.0 <= gap <= body * 0.35):
                continue
            up = (base - c['bottom']) / body
            dn = (c['top'] - min(x['top'] for x in big)) / body
            # 小数/多数排除：后接「.」或同字号数字（如 2.35cm、20 kg）不是指数
            nxt = ln[i + 1] if i + 1 < len(ln) else None
            if nxt is not None and nxt['size'] >= body * 0.86:
                if (nxt.get('text') or '') in ('.', u'．', u'。', ',', u'，'):
                    continue
                if (nxt.get('text') or '') in _SCR_DIG:
                    continue
            if 0.15 <= up <= 0.60:
                mp = _SUP_MAP
            elif 0.15 <= dn <= 0.60:
                mp = _SUB_MAP
            else:
                continue
            t = c['text'].translate(mp) if len(c['text']) == 1 else c['text']
            if t != c['text']:
                c['text'] = t
                n += 1
    return n


def _rows_subsup(page):
    """字符级重建行：把下沉/上浮的小字号字符归位并转 Unicode 上下标，返回 [(text, top, bottom)]。
    用于化学（C₇H₆O₃、Fe₂O₃）、物理（m/s²）这类下标被 pdfplumber 行聚类甩出正文的卷子。

    注意：数学/理化 PDF（MathType 导出）里指数常与正文同字号、只靠基线抬升，且分数是
    上下堆叠的两块，这套按字号二分的老办法会把它们摊平成「1 1 1 1」。真正的重建在
    `_rows_rich`，本函数保留给 `_page_rows` 兜底。"""
    chars = [c for c in page.chars if c['text'].strip()]
    if not chars:
        return []
    sizes = collections.Counter(round(c['size'], 1) for c in chars)
    body = sizes.most_common(1)[0][0]
    main, small = [], []
    for c in chars:
        (main if c['size'] >= body * 0.86 else small).append(c)
    main.sort(key=lambda c: (c['top'], c['x0']))
    lines = []
    for c in main:
        if lines and abs(c['top'] - lines[-1]['top']) <= body * 0.45:
            lines[-1]['chars'].append(c)
        else:
            lines.append({'top': c['top'], 'chars': [c]})
    for ln in lines:
        ln['base'] = min(x['top'] for x in ln['chars'])
        ln['bot'] = max(x['bottom'] for x in ln['chars'])
        ln['x0'] = min(x['x0'] for x in ln['chars'])
        ln['x1'] = max(x['x1'] for x in ln['chars'])
        ln['top'] = ln['base']
    for c in small:
        best, bd = None, 1e9
        for ln in lines:
            if c['x0'] < ln['x0'] - 8 or c['x0'] > ln['x1'] + 8:
                continue
            d = min(abs(c['top'] - ln['bot']), abs(c['top'] - ln['base']))
            if d < bd:
                bd, best = d, ln
        if best is None or bd > body * 0.8:
            continue
        dy = c['top'] - best['base']
        if body * 0.10 < dy <= body * 0.85:
            c['_k'] = 'sub'          # 基线以下、幅度不超过一个字高：下标
        elif -body * 0.85 <= dy < -body * 0.05:
            c['_k'] = 'sup'          # 基线以上：上标
        else:
            c['_k'] = None           # 同行小字（表格注、单位）：原位插入不转换
        best['chars'].append(c)
    out = []
    for ln in lines:
        cs = sorted(ln['chars'], key=lambda c: c['x0'])
        buf, prev = [], None
        for c in cs:
            t = c['text']
            if c.get('_k') == 'sub':
                t = t.translate(_SUB_MAP)
            elif c.get('_k') == 'sup':
                t = t.translate(_SUP_MAP)
            if prev is not None and c['x0'] - prev['x1'] > body * 0.55 and buf and not buf[-1].endswith(' '):
                buf.append(' ')
            buf.append(t)
            prev = c
        txt = ''.join(buf).strip()
        if txt:
            out.append((txt, ln['base'], ln['bot']))
    return out


def _gutter_x(page, min_words=20, min_gap=24):
    """D249 双栏检测：返回左右栏之间空白带的中心 x；不是左右双栏返回 None。

    判据全在版面层，不看内容：
      1) 本页词数 ≥ 50（太少判不了）；
      2) 词在 x 轴的投影里有一段 ≥24pt 的连续空白（4pt 桶，正常词间距 4–8pt 到不了 24pt）；
      3) 该空白中心落在页面 32%–68%，排除左侧大面积留白（答题卡/答案栏）；
      4) 空白左右各有 ≥18% 的词，且横跨空白中心的词 ≤10%（表格卷必然违反这条）。
    """
    try:
        words = page.extract_words(x_tolerance=1, y_tolerance=2)
    except Exception:
        return None
    if len(words) < min_words:
        return None
    bx0, by0, bx1, by1 = page.bbox
    W = bx1 - bx0
    if W < 100:
        return None
    n = int(W // 4) + 1
    cov = [0] * n
    for w in words:
        a = max(0, int((w['x0'] - bx0) // 4))
        b = min(n - 1, int((w['x1'] - bx0) // 4))
        for i in range(a, b + 1):
            cov[i] += 1
    best = None
    i = 0
    while i < n:
        if cov[i] == 0:
            j = i
            while j < n and cov[j] == 0:
                j += 1
            L = (j - i) * 4
            gx0, gx1 = bx0 + i * 4, bx0 + j * 4
            gc = (gx0 + gx1) / 2.0
            # 只在「页面中段」的空白里挑：页边留白往往比栏间距更宽，不能让它抢走
            if L >= min_gap and bx0 + W * 0.32 <= gc <= bx0 + W * 0.68:
                if best is None or L > best[0]:
                    best = (L, gx0, gx1)
            i = j
        else:
            i += 1
    if not best:
        return None
    L, gx0, gx1 = best
    gc = (gx0 + gx1) / 2.0
    left = sum(1 for w in words if w['x1'] <= gx0)
    right = sum(1 for w in words if w['x0'] >= gx1)
    cross = sum(1 for w in words if w['x0'] < gc < w['x1'])
    if left < len(words) * 0.18 or right < len(words) * 0.18:
        return None
    if cross > len(words) * 0.10:
        return None
    return gc


_FRAG_BLOCK = re.compile(r'(?<![0-9])([0-9\\-−…\\.])(?![0-9])(?:\\s+|(?<![0-9]))?')


def _frag_score(txt):
    """碎片度：连续孤立数字块越多越差（「1 1 1 1」「− a n b 3」这类）"""
    if not txt:
        return 99
    toks = txt.split(' ')
    lon = sum(1 for t in toks if len(t) <= 2 and re.match(u'[0-9\\-−+*/.)(]', t or 'x'))
    return lon


def _rows_rich(page, tol=2.0, gap_ratio=0.55):
    """Geometry rebuild v2 (R01)：竖排分数合并为 a/b，上下标转 Unicode，行按精确基线聚合。

    依据 pdfplumber 的 char matrix（精确基线）而非 top 近似值：
      1) 基线聚类 → 按 x 间隙切块；
      2) 上下两块同列、字号相当、中间夹横线（或无横线但很短）→ 判为分数，拼 `上/下`，
         并把归属行定在夹着它的正文行，避免分子分母各自成行把题干打散；
      3) 小字号块紧贴大字号块右侧且基线上抬/下沉 2.5pt 以上 → 上标/下标；
      4) 其余块按基线聚成行，块间按间隙补空格。
    """
    chars = [c for c in page.chars if c['text'].strip()]
    if len(chars) < 12:
        return []
    body = collections.Counter(round(c['size'], 1) for c in chars).most_common(1)[0][0]

    def base(c):
        m = c.get('matrix') or (0, 0, 0, 0, 0, 0)
        return m[5]

    cl = []
    for c in sorted(chars, key=lambda c: -base(c)):
        b = base(c)
        if cl and abs(cl[-1]['b'] - b) <= tol:
            cl[-1]['cs'].append(c)
        else:
            cl.append({'b': b, 'cs': [c]})
    toks = []
    for L in cl:
        cs = sorted(L['cs'], key=lambda c: c['x0'])
        cur = [cs[0]]
        for c in cs[1:]:
            if c['x0'] - cur[-1]['x1'] > body * gap_ratio:
                toks.append({'b': L['b'], 'cs': cur})
                cur = [c]
            else:
                cur.append(c)
        toks.append({'b': L['b'], 'cs': cur})
    for t in toks:
        t['x0'] = min(c['x0'] for c in t['cs'])
        t['x1'] = max(c['x1'] for c in t['cs'])
        t['top'] = min(c['top'] for c in t['cs'])
        t['bot'] = max(c['bottom'] for c in t['cs'])
        t['sz'] = round(max(c['size'] for c in t['cs']), 1)
        t['txt'] = ''.join(c['text'] for c in t['cs'])

    hys = []
    for l in page.lines:
        if abs(l['top'] - l['bottom']) < 1.5 and abs(l['x1'] - l['x0']) > 2:
            hys.append((l['top'] + l['bottom']) / 2)
    for r in page.rects:
        if r['height'] < 3 and r['width'] > 2:
            hys.append((r['top'] + r['bottom']) / 2)

    used = set()
    units = []
    for i, lo in enumerate(toks):
        if i in used:
            continue
        for j, up in enumerate(toks):
            if j in used or j == i:
                continue
            dh = up['b'] - lo['b']
            if not (6 < dh < 22):
                continue
            if max(up['sz'], lo['sz']) / min(up['sz'], lo['sz']) > 1.35:
                continue
            lc, uc = (lo['x0'] + lo['x1']) / 2, (up['x0'] + up['x1']) / 2
            wl, wu = lo['x1'] - lo['x0'], up['x1'] - up['x0']
            short = min(len(lo['txt']), len(up['txt']))
            if short <= 2:
                # 复合分数：分子是式子、分母是单个数字（−2x²y/5），只要求中心对齐
                if abs(lc - uc) > max(6, 0.5 * min(wl, wu) + 2):
                    continue
            else:
                if abs(lc - uc) > max(5, (lo['x1'] - lo['x0']) * 0.5):
                    continue
                if abs(wl - wu) > max(5, 0.45 * max(wl, wu)):
                    continue
            if not lo['txt'].strip() or not up['txt'].strip():
                continue
            if re.search(u'[\\u4e00-\\u9fff]', lo['txt'] + up['txt']):
                continue
            if not any(lo['b'] + 1 <= y <= up['b'] - 1 for y in hys) and max(len(lo['txt']), len(up['txt'])) > 4:
                continue
            ymid = lo['b']
            for t in toks:
                if t is lo or t is up or t['b'] in (lo['b'], up['b']):
                    continue
                if lo['b'] < t['b'] < up['b'] and t['sz'] > body * 0.8:
                    ymid = t['b']
                    break
            units.append((ymid, lo['x0'], lo['x1'], '%s/%s' % (up['txt'].strip(), lo['txt'].strip()),
                          up['top'], lo['bot']))
            used.add(i); used.add(j)
            if os.environ.get('R01_DEBUG'):
                print('[r01] FRAC %s/%s x=%.1f' % (up['txt'], lo['txt'], lo['x0']))
            break
    for k, t in enumerate(toks):
        if k in used:
            continue
        if t['sz'] <= body * 0.80 and len(t['txt']) <= 5 and not re.search(u'[\\u4e00-\\u9fff]', t['txt']):
            nb = [o for m, o in enumerate(toks) if m not in used and o['sz'] > body * 0.80
                  and abs(o['b'] - t['b']) < body * 0.85
                  and -0.9 * body <= t['x0'] - o['x1'] <= 0.35 * body
                  and not re.search(u'[\\u4e00-\\u9fff]', o['txt'][-2:])]
            if nb:
                host = min(nb, key=lambda o: abs(o['x1'] - t['x0']))
                lift = t['b'] - host['b']
                if 2.5 <= abs(lift) <= body * 0.85:
                    host['txt'] += t['txt'].translate(_SUP_MAP if lift > 0 else _SUB_MAP)
                    host['x1'] = max(host['x1'], t['x1'])
                    used.add(k)
    for k, t in enumerate(toks):
        if k in used:
            continue
        units.append((t['b'], t['x0'], t['x1'], t['txt'], t['top'], t['bot']))

    units.sort(key=lambda u: -u[0])
    rows = []
    for u in units:
        if rows and abs(rows[-1]['y'] - u[0]) <= body * 0.55:
            rows[-1]['us'].append(u)
        else:
            rows.append({'y': u[0], 'us': [u]})
    out = []
    for r in rows:
        us = sorted(r['us'], key=lambda u: u[1])
        buf, prev_x1 = [], None
        for u in us:
            if prev_x1 is not None and u[1] - prev_x1 > body * 0.55 and buf and not buf[-1].endswith(' '):
                buf.append(' ')
            buf.append(u[3])
            prev_x1 = u[2]
        txt = ''.join(buf).strip()
        if txt:
            top = min(u[4] for u in us)
            bot = max(u[5] for u in us)
            out.append([txt, top, bot])
    out.sort(key=lambda z: z[1])
    return out


_ABS_QNO = re.compile(u'^\\s*(\\d{1,3})\\s*[．.、]')
_ABS_SUB = re.compile(u'^\\s*[（(]\\s*(\\d{1,2})\\s*[）)]')
_ABS_HAN = re.compile(u'[\\u4e00-\\u9fff]')
# 碎片必须带数学成分：纯数字/纯标点多半是表格或选项残留，吸上去只会把邻行内容灌进本题
_ABS_MATH = re.compile(u'[A-Za-z\\u2212\\u00b1\\u00d7\\u00f7\\u2260\\u2264\\u2265\\u221e\\u221a\\u03c0\\u03b8\\u00b0\\u00b7\\u22ef\\u2202]|[-+*/=<>^_{}]')


def _absorb_rows(rs):
    # type: (list) -> list
    """行切块吸附（D251）：把被切开、落到上一题末尾的公式碎片行（分式分子/分母、
    上下标残片）的 y 吸附到与它垂直重叠且 x 被它包含的那一整行 —— 排序后紧跟该行，
    切题时归到正确的题。只改 top/bottom，不改文本、不删行、不并题。

    rs: [{'t','top','bot','col','x0','x1','sw'}]；返回 [text, top, bottom, col]。

    碎片判据（宁缺勿错，2026-12-13 收紧）：无汉字、长度<=12、宽度<18%栏宽、
    含字母或数学运算符（纯数字/纯标点不吸）、非单个纯字母、非题号/小题号、
    无控制字符、且不是宿主行的子串。
    宿主判据：必须是含汉字的正文行；碎片中心落在宿主行中心 ±0.75 倍行高内；
    碎片横向完全被宿主行文本区间包住，且宽度不超过宿主行 35%。
    """
    if not rs:
        return []
    srt = sorted(rs, key=lambda z: (z['col'], z['top']))
    for R in srt:
        t = (R['t'] or '').strip()
        if not t or len(t) > 12 or _ABS_HAN.search(t):
            continue
        if not _ABS_MATH.search(t):
            continue
        if len(t) == 1 and t.isalpha():
            continue
        if any(ord(c) < 32 and c != '\t' for c in t):
            continue
        if _ABS_QNO.match(t) or _ABS_SUB.match(t):
            continue
        w = R['x1'] - R['x0']
        if w >= 0.18 * (R.get('sw') or 600):
            continue
        ctr = (R['top'] + R['bot']) / 2.0
        best = None
        for j, P in enumerate(srt):
            if P is R or P['col'] != R['col']:
                continue
            pt = (P['t'] or '').strip()
            if not _ABS_HAN.search(pt):
                continue
            h = P['bot'] - P['top']
            if h <= 0:
                continue
            d = abs(ctr - (P['top'] + P['bot']) / 2.0)
            if d > 0.75 * h:
                continue
            if not (R['x0'] >= P['x0'] - 2 and R['x1'] <= P['x1'] + 2):
                continue
            if w > 0.35 * (P['x1'] - P['x0']):
                continue
            key = '_'.join(t.split())
            if key and key in '_'.join(pt.split()):
                continue
            if best is None or d < best[1]:
                best = (j, d)
        if best:
            P = srt[best[0]]
            R['top'] = P['top'] + 0.5
            R['bot'] = P['top'] + 1.0
    return [[R['t'], R['top'], R['bot'], R['col']] for R in rs]


def _page_rows(page, subsup, rich=False, absorb=False):
    """一页的行：[text, top, bottom, col]。col 0 左栏 / 1 右栏（单栏全是 0）。
    absorb=True 时对标准抽行结果做「行切块吸附」（_absorb_rows），数学卷用。

    D249：双栏卷若直接 `page.extract_text_lines()`，同一水平带上的左右栏文字会被
    拼成一行（「1．计算… 2．方程…」挤在一起），后面按题号切题必然错位。这里先检出
    栏间空白，分两栏各自抽行，返回时靠 col 区分，由调用方按 (col, top) 排序 —— 阅读
    顺序变成「左栏自上而下，再右栏自上而下」。

    subsup（化学/物理/科学）：走 `_rows_subsup`（按字号二分）—— 这三科验证过，别动。
    rich（数学 R01）：走 `_rows_rich`（精确基线几何重建），与标准抽行按碎片度择优，
                     只在明显更低碎片时才替换，避免把正常的卷改坏。
    """
    if subsup:
        rows = [[t, tp, bt, 0] for (t, tp, bt) in _rows_subsup(page)]
        if len(rows) >= 3:
            return rows, None
    g = _gutter_x(page, min_words=20)
    if not g and rich and not subsup:
        # R01：MathType 单栏卷几何重建 vs 标准抽行，按「数字碎片度」择优（双栏不走这里）
        try:
            rich = _rows_rich(page)
        except Exception:
            rich = []
        std = []
        try:
            std = [{'t': (r['text'] or '').strip(), 'top': r['top'], 'bot': r['bottom'], 'col': 0,
                    'x0': r.get('x0') or 0, 'x1': r.get('x1') or page.width, 'sw': page.width}
                   for r in page.extract_text_lines(x_tolerance=2, y_tolerance=4) if (r['text'] or '').strip()]
        except Exception:
            std = []
        if len(rich) >= 3 and (not std or sum(_frag_score(x[0]) for x in rich) < sum(_frag_score(x['t']) for x in std)):
            return [[t, tp, bt, 0] for (t, tp, bt) in rich], None
        if std:
            return (_absorb_rows(std) if absorb else
                    [[z['t'], z['top'], z['bot'], z['col']] for z in std]), None
    if g:
        out = []
        for col, sub in ((0, page.crop((page.bbox[0], page.bbox[1], g, page.bbox[3]))),
                         (1, page.crop((g, page.bbox[1], page.bbox[2], page.bbox[3])))):
            try:
                for r in sub.extract_text_lines(x_tolerance=2, y_tolerance=4):
                    t = (r['text'] or '').strip()
                    if t:
                        out.append({'t': t, 'top': r['top'], 'bot': r['bottom'], 'col': col,
                                    'x0': r.get('x0') or 0, 'x1': r.get('x1') or sub.width, 'sw': sub.width})
            except Exception:
                pass
        if len(out) >= 3:
            return (_absorb_rows(out) if absorb else
                    [[z['t'], z['top'], z['bot'], z['col']] for z in out]), g
    rows = []
    try:
        for r in page.extract_text_lines(x_tolerance=2, y_tolerance=4):
            t = (r['text'] or '').strip()
            if t:
                rows.append({'t': t, 'top': r['top'], 'bot': r['bottom'], 'col': 0,
                             'x0': r.get('x0') or 0, 'x1': r.get('x1') or page.width, 'sw': page.width})
    except Exception:
        txt = page.extract_text(x_tolerance=2, y_tolerance=4) or ''
        rows = [[x.strip(), 0, 0, 0] for x in txt.split('\n')]
        return rows, None
    return (_absorb_rows(rows) if absorb else
            [[z['t'], z['top'], z['bot'], z['col']] for z in rows]), None


def _lg(msg):
    try:
        print('LOG:' + msg.encode('ascii', 'replace').decode('ascii'))
    except Exception:
        pass
    try:
        with open(r'E:\jin\netclass\data\export\fx_dbg.log', 'a', encoding='utf-8') as f:
            f.write(msg + u'\n')
    except Exception:
        pass


# ---------------- cmap 还原：数学斜体变量等被 pdfplumber 抽丢的字符 ----------------
# 背景：CambriaMath 这类 Type0(CID) 字体，pdfplumber 的 ToUnicode 反查不到就把整个字丢掉，
# 题干里 x/y/a 等变量整个消失（"x=2y-1" 抽成 "= 2 - 1"）；旧版抽取则把反查失败的字符写成
# U+FFFD。两条路都不可用。这里用 pymupdf 的 texttrace 拿到每字的 gid，再用字体自带 cmap
# （gid -> unicode）反查真实字符，按坐标补回 pdfplumber 的 chars —— 修在抽取层，落在题干里。
_CMAP_CACHE = {}
_MATH_ALNUM = (0x1D400, 0x1D7FF)


def _font_cmaps(doc):
    key = getattr(doc, 'name', '') or ''
    if key and key in _CMAP_CACHE:
        return _CMAP_CACHE[key]
    out = {}
    try:
        from fontTools.ttLib import TTFont, TTCollection
        for i in range(doc.page_count):
            for f in doc[i].get_fonts(full=True):
                base, xref = f[3], f[0]
                if base in out:
                    continue
                try:
                    _nm, _ext, _sub, buf = doc.extract_font(xref)
                    try:
                        tt = TTFont(io.BytesIO(buf))
                    except Exception:
                        tt = TTCollection(io.BytesIO(buf)).fonts[0]
                    cm = tt.getBestCmap() or {}
                    out[base] = {tt.getGlyphID(g): u for u, g in cm.items()}
                except Exception:
                    out[base] = {}
    except Exception:
        pass
    if key:
        _CMAP_CACHE[key] = out
    return out


def _cmap_of(cmaps, fontname):
    tab = cmaps.get(fontname)
    if tab:
        return tab
    tail = (fontname or '').split('+')[-1]
    for base, t in cmaps.items():
        if t and base.split('+')[-1] == tail:
            return t
    return None


def cmap_patch_page(page, doc_page):
    """把 pdfplumber 抽丢的字（数学斜体变量、代理区乱码）按 gid->cmap 补回 chars，返回补了几个。"""
    if os.environ.get('PARSE_CMAP', '1') == '0':
        return 0
    try:
        cmaps = _font_cmaps(doc_page.parent)
        if not cmaps or not any(cmaps.values()):
            return 0
        chars = page.chars
        objs = page.objects.get('char')
    except Exception:
        return 0
    if not objs:
        return 0
    have = set()
    tr_ok = []          # (tr_y0, pl_top)，用来校准两套坐标系在 y 上的差
    for ch in chars:
        try:
            key = (round(float(ch['x0']), 1), round(float(ch['top']), 1))
            have.add(key)
        except Exception:
            pass
    add = []
    try:
        spans = list(doc_page.get_texttrace())
    except Exception:
        return 0
    # 第一遍：收正常字符，按 x 对齐求 dy（trace 的字形框顶 vs pdfplumber 的 top）
    tra = []
    for span in spans:
        f0 = span.get('font') or ''
        fn = f0.decode('latin-1') if isinstance(f0, (bytes, bytearray)) else str(f0)
        tab = _cmap_of(cmaps, fn)
        for c in span.get('chars', []):
            try:
                uni, gid, bb = c[0], c[1], c[3]
            except Exception:
                continue
            tra.append((fn, tab, uni, gid, float(bb[0]), float(bb[1]), float(bb[2]), float(bb[3])))
    plx = {}
    for ch in chars:
        try:
            plx.setdefault(round(float(ch['x0']), 1), (float(ch['top']), (ch.get('fontname') or '').split('+')[-1]))
        except Exception:
            pass
    dys_by = {}
    for (fn, tab, uni, gid, x0, y0, x1, y1) in tra:
        if not uni or uni == 0xFFFD or 0xD800 <= uni <= 0xDFFF or _MATH_ALNUM[0] <= uni <= _MATH_ALNUM[1]:
            continue
        pi = plx.get(round(x0, 1))
        if pi is not None:
            dys_by.setdefault(pi[1], []).append(pi[0] - y0)

    def _dy(fn):
        arr = dys_by.get((fn or '').split('+')[-1]) or []
        if len(arr) < 3:
            return None         # 该字体没有同位置的正常字符可校准，就不补，宁缺勿错
        arr.sort()
        return arr[len(arr) // 2]

    for (fn, tab, uni, gid, x0, y0, x1, y1) in tra:
        if not tab:
            continue
        math_alnum = _MATH_ALNUM[0] <= uni <= _MATH_ALNUM[1]
        if uni and uni != 0xFFFD and not (0xD800 <= uni <= 0xDFFF) and not math_alnum:
            continue          # 原样取得到的字不补，免得重复
        u = tab.get(gid)
        if not u:
            continue
        s = unicodedata.normalize('NFKC', chr(u))
        if not s or s == u'\ufffd':
            continue
        dy = _dy(fn)
        if dy is None:
            continue
        key = (round(x0, 1), round(y0, 1))
        if key in have:
            continue
        have.add(key)
        add.append({'object_type': 'char', 'text': s,
                    'x0': x0, 'x1': x1,
                    'top': y0 + dy, 'bottom': y1 + dy,
                    'y0': y0 + dy, 'y1': y1 + dy,
                    'doctop': y0 + dy,
                    'width': x1 - x0, 'height': y1 - y0,
                    'fontname': fn, 'size': abs(y1 - y0),
                    'upright': True, 'adv': x1 - x0})
    if not add:
        return 0
    objs.extend(add)
    try:
        page._textmap = None      # 丢掉按旧 chars 算出来的行
    except Exception:
        pass
    return len(add)


def _rows_xaware(page, doc_page, pno, prefix, media_dir, images):
    """数学卷专用：用 span 坐标重建行，把公式图按 x 插进所属行的空位（而不是一律甩到行尾）。

    D25x：伪文本层卷里公式是图，pdfplumber 按「图在行的上方/下方」决定挂到 prev/nxt，
    结果一张行内公式被 append 到行尾，题干变成「如图，在 中，=72，将 绕点C旋转…」。
    这里改成：先聚文字行（span 中心 y，容差 0.62 行高），再把图按「x 中心落在行宽内 +
    y 差最小」派进该行，行内按 x 排序拼接。
    """
    import pymupdf
    figs = []
    if media_dir:
        try:
            seen = []
            for im in doc_page.get_images(full=True):
                for r in doc_page.get_image_rects(im[0]):
                    if r.width >= 2 and r.height >= 2:
                        seen.append((r.x0, r.y0, r.x1, r.y1))
            figs = seen
        except Exception:
            figs = []
        if not figs:
            try:
                figs = _page_figure_rects(doc_page, page.width, page.height)
            except Exception:
                figs = []
    placed = []
    pw = getattr(page, 'width', 0) or 0
    ph = getattr(page, 'height', 0) or 0
    for k, (x0, y0, x1, y1) in enumerate(figs, 1):
        fw, fh = x1 - x0, y1 - y0
        fcyf = (y0 + y1) / 2.0
        if pw and ph:
            # 水印/底图：整页大图、或页眉页脚的大块二维码/机构水印，一律不裁不归位
            if fw > pw * 0.40 or fh > ph * 0.40:
                continue
            if fw > 150 and fh > 120 and (fcyf < 60 or fcyf > ph - 70):
                continue
        fn = '%s_x%d_%d_%d.png' % (prefix, pno + 1, k, int(round(x0)))
        out = os.path.join(media_dir, fn)
        if not os.path.exists(out):
            try:
                clip = pymupdf.Rect(x0, y0, x1, y1) & doc_page.rect
                if clip.width < 2 or clip.height < 2:
                    continue
                pix = doc_page.get_pixmap(clip=clip, dpi=300)
                pix.save(out)
                if os.path.getsize(out) == 0:
                    os.remove(out)
                    continue
            except Exception:
                continue
        images.append(fn)
        placed.append((fn, x0, y0, x1, y1))

    d = doc_page.get_text('dict')
    units = []
    for b in d['blocks']:
        if b.get('type') != 0:
            continue
        for ln in b.get('lines', []):
            for sp in ln.get('spans', []):
                t = re.sub(u'[ \u3000]+', u' ', sp['text'] or u'')
                if not t.strip():
                    continue
                units.append({'t': t, 'b': sp['bbox'], 'sz': sp['size'] or 10})
    units.sort(key=lambda u: ((u['b'][1] + u['b'][3]) / 2.0, u['b'][0]))
    rows = []
    for u in units:
        cy = (u['b'][1] + u['b'][3]) / 2.0
        h = (u['b'][3] - u['b'][1]) or 10
        if rows and abs(cy - rows[-1]['cy']) <= max(6.0, h * 0.62):
            rows[-1]['u'].append(u)
            n = len(rows[-1]['u'])
            rows[-1]['cy'] = (rows[-1]['cy'] * (n - 1) + cy) / n
        else:
            rows.append({'cy': cy, 'u': [u]})
    for r in rows:
        r['x0'] = min(u['b'][0] for u in r['u'])
        r['x1'] = max(u['b'][2] for u in r['u'])
        r['h'] = max((u['b'][3] - u['b'][1]) for u in r['u'])
    # --- 竖排分式合并：分子在上、分母在下，x 居中且紧贴 → 合成 a/b ---
    def _fracish(t):
        t = re.sub(u'\\s+', '', t or u'')
        if not t or len(t) > 10:
            return False
        if re.search(u'[一-龥]', t):
            return False
        return bool(re.fullmatch(u'[0-9A-Za-z√∛﹣\\-+×÷*/^()（）\\[\\]{}．.°′″√㎡]*', t))

    merged_rows = []
    i = 0
    while i < len(rows):
        r = rows[i]
        nxt = rows[i + 1] if i + 1 < len(rows) else None
        if nxt is not None:
            ta = u''.join(u['t'] for u in sorted(r['u'], key=lambda u: u['b'][0])).strip()
            tb = u''.join(u['t'] for u in sorted(nxt['u'], key=lambda u: u['b'][0])).strip()
            gap = nxt['cy'] - r['cy']
            # 形态二：一行里有多个分式（「C．1 D．−1」下面一行「2023 2023」），按列配对
            tb_flat = re.sub(u'\\s+', u'', tb)
            if (6.0 <= gap <= 22.0 and tb_flat and len(tb_flat) <= 16
                    and re.fullmatch(u'[0-9﹣\\-+.]+', tb_flat)
                    and re.search(u'[A-DＡ-Ｄ]\\s*[．.]|[．.]\\s*[A-DＡ-Ｄ]', re.sub(u'\\s+', u'', ta))):
                au = sorted(r['u'], key=lambda u: u['b'][0])
                used = set()
                pair = 0
                for v in sorted(nxt['u'], key=lambda u: u['b'][0]):
                    best = None
                    bd = 1e9
                    for j, u0 in enumerate(au):
                        if j in used or u0.get('img'):
                            continue
                        tx = re.sub(u'\\s+', u'', u0['t'] or u'')
                        if not _fracish(tx) or re.fullmatch(u'[A-DＡ-Ｄ]?[．.、]', tx):
                            continue
                        d = abs((u0['b'][0] + u0['b'][2]) / 2.0 - (v['b'][0] + v['b'][2]) / 2.0)
                        if d < bd:
                            bd, best = d, j
                    if best is not None and bd < 30:
                        u0 = au[best]
                        u0['t'] = u'%s/%s' % (re.sub(u'\\s+', u'', u0['t']),
                                              re.sub(u'\\s+', u'', v['t'] or u''))
                        used.add(best)
                        pair += 1
                if pair:
                    merged_rows.append(r)
                    i += 2
                    continue
            if (6.0 <= gap <= 22.0 and _fracish(ta) and _fracish(tb)
                    and abs((r['x0'] + r['x1']) / 2.0 - (nxt['x0'] + nxt['x1']) / 2.0) < 14
                    and (r['x1'] - r['x0']) < 120 and (nxt['x1'] - nxt['x0']) < 120):
                num = re.sub(u'\\s+', '', ta)
                den = re.sub(u'\\s+', '', tb)
                unit = {'t': u'%s/%s' % (num, den),
                        'b': (min(r['x0'], nxt['x0']), r['u'][0]['b'][1],
                              max(r['x1'], nxt['x1']), nxt['u'][0]['b'][3]),
                        'sz': 10}
                r['u'] = [unit]
                r['x0'], r['x1'] = unit['b'][0], unit['b'][2]
                r['h'] = max(r['h'], unit['b'][3] - unit['b'][1])
                r['cy'] = (unit['b'][1] + unit['b'][3]) / 2.0
                merged_rows.append(r)
                i += 2
                continue
        merged_rows.append(r)
        i += 1
    rows = merged_rows

    # --- 题目区块：按「题号行」（1． 2． …）切分，图只允许归本区块，避免串题 ---
    tnum = []
    for i, r in enumerate(rows):
        t = u''.join(u['t'] for u in sorted(r['u'], key=lambda u: u['b'][0])).strip()
        # 注意：伪文本层里「1．」常被拆成「．」和「1」两个 span，拼接顺序可能颠倒，
        # 因此用 search 而不是 match，并要求该行是长文本行（排除表格里的数字）
        if r['x0'] <= 95 and len(t) >= 8 and re.search(u'\\d{1,3}\\s*[．.、]', t):
            tnum.append(i)
    blocks = []
    for j, i0 in enumerate(tnum):
        top = rows[i0]['cy'] - 8
        bot = (rows[tnum[j + 1]]['cy'] - 8) if j + 1 < len(tnum) else 1e9
        blocks.append((top, bot))
    opt_rows = []
    for r in rows:
        txt = u''.join(u['t'] for u in r['u'])
        if len(re.findall(u'[A-DＡ-Ｄ]', txt)) >= 3 and (r['x1'] - r['x0']) > 180:
            opt_rows.append(r)

    def _blk(cy):
        for (top, bot) in blocks:
            if top <= cy < bot:
                return (top, bot)
        return None

    rest = []
    for fn, x0, y0, x1, y1 in placed:
        fcy = (y0 + y1) / 2.0
        blk = _blk(fcy)
        if blk is None:
            rest.append([u'【IMG:%s】' % fn, y0, y1, 0])
            continue
        rows_b = [r for r in rows if blk[0] <= r['cy'] < blk[1]]
        opt_b = [r for r in opt_rows if blk[0] <= r['cy'] < blk[1]]
        best = -1e9
        cand = None
        for r in rows_b:
            rh = r['h']
            ov = min(y1, r['cy'] + rh / 2.0) - max(y0, r['cy'] - rh / 2.0)
            if ov > best:
                best = ov
                cand = r
        if cand is not None and best < -6.0:
            cand = None
        if cand is not None and best <= 0.5 and (y1 - y0) > 20:
            # 图块紧贴在行下方（仅边界相接）→ 按原卷排版独立成行，不要插进题干把题号切断
            cand = None
        if cand is None:
            # 选项行兜底：图块在「A．B．C．D．」行的 x 范围内、y 相差 < 45pt → 归入该选项行
            for r in opt_b:
                if x0 >= r['x0'] - 2 and x1 <= r['x1'] + 45 and abs(fcy - r['cy']) < 45:
                    cand = r
                    break
        if cand is not None and ((x1 - x0) > 150 or (y1 - y0) > 46):
            # 大图：只有落在「A．B．C．D．」选项行上才留行内（选项剪影图），否则独立成行
            txt = u''.join(u['t'] for u in cand['u'])
            if len(re.findall(u'[A-DＡ-Ｄ]', txt)) < 3:
                cand = None
        if cand is None:
            _lg(u'FX rest %s fcy=%.1f blk=%s rows_b=%d best=%.1f' % (fn, fcy, blk, len(rows_b), best))
            rest.append([u'【IMG:%s】' % fn, y0, y1, 0])
            continue
        _lg(u'FX hit %s -> %s' % (fn, u''.join(u['t'] for u in cand['u'])[:30]))
        cand['u'].append({'t': u'【IMG:%s】' % fn, 'b': (x0, y0, x1, y1), 'sz': 10, 'img': True})
    out = []
    for r in rows:
        r['u'].sort(key=lambda u: u['b'][0])
        buf = u''
        last = None
        for u in r['u']:
            if last is not None and u['b'][0] - last > 5 and not u.get('img') and buf[-1:] not in (u' ',):
                buf += u' '
            buf += u['t']
            last = u['b'][2]
        t = re.sub(u'[ ]{2,}', u' ', buf).strip()
        if t:
            out.append([t, r['cy'] - r['h'] / 2.0, r['cy'] + r['h'] / 2.0, 0])
    return out + rest


def extract_pdf(path, media_dir=None, prefix='r', subsup=False, rich=False, xaware=False, absorb=False):
    """PDF：文字用 pdfplumber 取行，图（位图+矢量）按页裁成 png 并以【IMG:】插回上一行"""
    import pdfplumber
    import pymupdf
    lines = []
    images = []
    pages = []
    doc = pymupdf.open(path)
    try:
        with pdfplumber.open(path) as pdf:
            for pno, page in enumerate(pdf.pages):
                try:
                    n_cm = cmap_patch_page(page, doc[pno])
                    if n_cm:
                        _lg('cmap[p%d] 补字 %d' % (pno + 1, n_cm))
                except Exception as _ecm:
                    _lg('cmap[p%d] 跳过: %s' % (pno + 1, _ecm))
                if os.environ.get('PARSE_SCRIPT', '1') != '0':
                    try:
                        n_ss = script_mark_page(page)
                        if n_ss:
                            _lg('script[p%d] 上下标 %d' % (pno + 1, n_ss))
                    except Exception as _ess:
                        _lg('script[p%d] 跳过: %s' % (pno + 1, _ess))
                rows = []
                gutter = None
                if xaware and not subsup:
                    try:
                        rows = _rows_xaware(page, doc[pno], pno, prefix, media_dir, images)
                    except Exception:
                        rows = []
                if not rows:
                    try:
                        rows, gutter = _page_rows(page, subsup, rich, absorb)
                    except Exception:
                        gutter = None
                        txt = page.extract_text(x_tolerance=2, y_tolerance=4) or ''
                        rows = [[x.strip(), 0, 0, 0] for x in txt.split('\n')]
                rows.sort(key=lambda z: (z[3], z[1]))
                symm = _page_sym_map(page)
                if symm:
                    for row in rows:
                        for ch, to in symm.items():
                            if ch in row[0]:
                                row[0] = row[0].replace(ch, to)
                figs = []
                if media_dir and not xaware:
                    try:
                        figs = _page_figure_rects(doc[pno], page.width, page.height)
                    except Exception:
                        figs = []
                for k, (x0, y0, x1, y1) in enumerate(figs, 1):
                    fn = '%s_p%d_%d.png' % (prefix, pno + 1, k)
                    out = os.path.join(media_dir, fn)
                    if not os.path.exists(out):
                        try:
                            clip = pymupdf.Rect(x0, y0, x1, y1) & doc[pno].rect
                            if clip.width < 2 or clip.height < 2:
                                continue        # 图框落在 cropbox 外，切不出东西
                            pix = doc[pno].get_pixmap(clip=clip, dpi=300)
                            pix.save(out)
                            if os.path.getsize(out) == 0:
                                os.remove(out)      # 图框越界会落出 0 字节文件，
                                continue            # 删掉才不会被下次的 exists 判断永久化
                        except Exception:
                            if os.path.exists(out) and os.path.getsize(out) == 0:
                                os.remove(out)
                            continue
                    images.append(fn)
                    # 插到最近的一行：图在行下方就接在上一行，图在行上方就接到下一行行首
                    # D249：双栏页只在本栏的行里找，否则左栏的图会挂到右栏的行上
                    ccol = 0
                    if gutter:
                        ccol = 0 if (x0 + x1) / 2.0 < gutter else 1
                    prev = None
                    nxt = None
                    for idx, (txt, top, bot, col) in enumerate(rows):
                        if col != ccol:
                            continue
                        if bot <= y0 + 4:
                            prev = idx
                        elif top >= y1 - 4 and nxt is None:
                            nxt = idx
                    gap_prev = (y0 - rows[prev][2]) if prev is not None else 1e9
                    gap_next = (rows[nxt][1] - y1) if nxt is not None else 1e9
                    # D250：图正好压在两条行中间时不抢下一行 —— 跨题边界图归上一题，
                    # 否则第 N 题末尾的图会被挂到第 N+1 题行首（#1286136 就是这种串图）。
                    if nxt is not None and gap_next < gap_prev - 6:
                        rows[nxt][0] = ('【IMG:%s】 ' % fn + rows[nxt][0]).strip()
                    elif prev is not None:
                        rows[prev][0] = (rows[prev][0] + ' 【IMG:%s】' % fn).strip()
                    else:
                        rows.append(['【IMG:%s】' % fn, y0, y1, ccol])
                        rows.sort(key=lambda z: (z[3], z[1]))
                pages.append(rows)
    finally:
        doc.close()
    # 页眉页脚：在多数页首/页尾重复出现的那几行（公众号、卷名、页码）整行丢
    cnt = {}
    for rows in pages:
        for tag in set([rows[0][0] if rows else ''] + [rows[-1][0] if rows else '']):
            if tag:
                cnt[tag] = cnt.get(tag, 0) + 1
    thresh = max(3, int(len(pages) * 0.34))
    repeat = set(t for t, c in cnt.items() if c >= thresh and len(t) <= 40)
    for rows in pages:
        for row in rows:
            txt = _fix_func_names(_fix_symbols(row[0]))
            if txt and txt not in repeat:
                lines.append(txt)
        lines.append('')
    return lines, images


def extract_text_lines(path, media_dir=None, prefix='r', subsup=False, rich=False, xaware=False, absorb=False):
    ext = os.path.splitext(path)[1].lower()
    if ext == '.docx':
        return extract_docx(path, media_dir, prefix)
    if ext == '.doc':
        return extract_doc(path, media_dir, prefix)
    if ext == '.pdf':
        return extract_pdf(path, media_dir, prefix, subsup=subsup, rich=rich, xaware=xaware, absorb=absorb)
    raise RuntimeError('不支持的格式 %s' % ext)


def convert_wmf_to_png(media_dir):
    """把 wmf/emf 图片转 png（依赖 Windows System.Drawing）"""
    try:
        import subprocess
        files = [f for f in os.listdir(media_dir) if f.lower().endswith(('.wmf', '.emf'))]
        if not files:
            return
        ps = r'''
Add-Type -AssemblyName System.Drawing
foreach($f in Get-ChildItem -LiteralPath "%s" -Include *.wmf,*.emf -Recurse){
  try{
    $img=[System.Drawing.Image]::FromFile($f.FullName)
    $out=Join-Path $f.DirectoryName ($f.BaseName + ".png")
    $bmp=New-Object System.Drawing.Bitmap($img.Width,$img.Height)
    $g=[System.Drawing.Graphics]::FromImage($bmp)
    $g.Clear([System.Drawing.Color]::White)
    $g.DrawImage($img,0,0,$img.Width,$img.Height)
    $bmp.Save($out,[System.Drawing.Imaging.ImageFormat]::Png)
    $g.Dispose(); $bmp.Dispose(); $img.Dispose()
  }catch{}
}
'''.replace('%s', media_dir.replace('\\', '\\\\'))
        subprocess.run(['powershell', '-NoProfile', '-NonInteractive', '-Command', ps],
                       capture_output=True, timeout=120)
    except Exception:
        pass



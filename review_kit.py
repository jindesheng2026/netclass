# -*- coding: utf-8 -*-
"""检查界面用的「原卷整页图」：定位页码 + 渲染 + 缓存。

三条现实情况决定了这里的写法：
1. 库里 68 万题的来源卷是 .doc/.docx（约 3.3 万卷），只有 36.7 万题来自 PDF
   —— 所以 Word 卷必须先转成 PDF 才能出整页图（本机 Word COM 可用，约 2.5 秒一卷，转一次就缓存）；
2. 图片文件名有两种：p{rid}_p{n}_{k}.png（带页码，可直接用）和 p{rid}_{k}.png（只有抽图序号，n 不是页码，
   早期版本错把它当页码，会让渲染越界失败）；
3. 页码的可靠来源不是文件名而是**在 PDF 里按题干文本搜位置**——搜到就用它，
   再判断题干尾部是否在同一页，不在就补下一页（跨页）。

所有失败一律返回「不知道页码」，退到第 1 页，并让页面明确写出「按第 1 页看起」，绝不假装准。
"""
import os
import re
import sys
import json
import subprocess
import threading
from normalize import stem_key as _norm
from normalize import stem_key as _key

_WORD_LOCK = threading.Lock()

BASE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(BASE, 'data')
CACHE = os.path.join(DATA, 'media', 'review')
SRC = os.path.join(CACHE, 'src')
DPI = 110

# 只认「_p{n}_」这种真页码段：p44505_002.png 里的 44505 不是页码
_PAGE_IN_NAME = re.compile(r'_p(\d+)_')
_PAGE_IN_IMG = re.compile(r'【IMG:[^】]*?_p(\d+)_[^】]*】')
_IMG_TAG = re.compile(r'【IMG:[^】]*】')


def _ensure():
    os.makedirs(CACHE, exist_ok=True)
    os.makedirs(SRC, exist_ok=True)


def to_pdf(rid):
    """给出可直接渲染的 PDF 路径：PDF 原样返回，Word 转一份缓存，其它格式 None。

    Word 每次转换都要起一个 Word 进程（约 2–3 秒），Flask 是多线程的，
    必须串行化，否则十个请求会同时拉起十个 Word，互相抢文件锁。
    """
    src = _source_path(rid)
    if not src or not os.path.exists(src):
        return None
    low = src.lower()
    if low.endswith('.pdf'):
        return src
    if not low.endswith(('.doc', '.docx')):
        return None
    _ensure()
    dst = os.path.join(SRC, '%d.pdf' % rid)
    if os.path.exists(dst) and os.path.getsize(dst) > 20000:
        return dst
    with _WORD_LOCK:
        if os.path.exists(dst) and os.path.getsize(dst) > 20000:  # 等锁期间别人转好了
            return dst
        tmp = dst + '.%d.tmp.pdf' % os.getpid()
        try:
            if os.path.exists(tmp):
                os.remove(tmp)
        except Exception:
            pass
        try:
            flags = 0x08000000 if os.name == 'nt' else 0  # CREATE_NO_WINDOW
            cp = subprocess.run([sys.executable, os.path.join(BASE, 'tools', 'w2pdf.py'), src, tmp],
                                capture_output=True, timeout=120, creationflags=flags)
            if cp.returncode == 0 and os.path.exists(tmp) and os.path.getsize(tmp) > 20000:
                os.replace(tmp, dst)
                return dst
            print('[review_kit] 转 PDF 失败 rid=%s rc=%s %s' % (rid, cp.returncode,
                                                              (cp.stdout or b'')[-300:]))
        except Exception as e:
            print('[review_kit] 转 PDF 异常 rid=%s %s' % (rid, e))
    return None


# ---------------------------------------------------------------- 页码
def pages_from_names(q):
    """老办法：从图片文件名推页码（只在真是 _p{n}_ 格式时有效）"""
    seen = []
    rid = q.get('resource_id')
    raw = q.get('images') or ''
    try:
        names = json.loads(raw) if raw else []
    except Exception:
        names = []
    for nm in names:
        for m in _PAGE_IN_NAME.finditer(nm or ''):
            n = int(m.group(1))
            if n != rid:  # 防把卷号当页码的老坑
                seen.append(n)
    for m in _PAGE_IN_IMG.finditer((q.get('stem') or '') + (q.get('analysis') or '') + (q.get('options') or '')):
        n = int(m.group(1))
        if n != rid:
            seen.append(n)
    return sorted(set(seen))


def locate(q):
    """定位这道题在原卷第几页。

    返回 {'pages': [..], 'total': N, 'exact': bool, 'pdf': path}
    exact=False 表示只是「从第 1 页看起」，页面要照实说。
    """
    rid = q.get('resource_id')
    pdf = to_pdf(rid)
    if not pdf:
        return {'pages': [], 'total': 0, 'exact': False, 'pdf': None}
    try:
        import pymupdf
    except Exception:
        import fitz as pymupdf
    try:
        doc = pymupdf.open(pdf)
    except Exception:
        return {'pages': [], 'total': 0, 'exact': False, 'pdf': pdf}
    total = doc.page_count
    head = _key(q.get('stem'))
    pages, exact = [], False
    first, used = None, 20
    for L in (30, 20, 12):
        k = head[:L]
        if len(k) < 8:
            continue
        for i in range(total):
            if k in _norm(doc[i].get_text()):
                first, used = i + 1, L
                break
        if first:
            break
    if first:
        pages = [first]
        exact = True
        # 题干尾部不在本页 → 这题跨页，补后页
        tailkey = head[-(used if len(head) >= used else len(head)):]
        if tailkey and tailkey not in _norm(doc[first - 1].get_text()) and first < total:
            pages.append(first + 1)
        # 解析页也算「后页」（解答常在下一块）
        ana = _key(q.get('analysis'))
        if ana and first < total and ana[:20] and ana[:20] not in _norm(doc[first - 1].get_text()):
            for i in range(first, min(total, first + 2)):
                if ana[:20] in _norm(doc[i].get_text()):
                    if (i + 1) not in pages:
                        pages.append(i + 1)
                    break
    if not pages:
        for n in pages_from_names(q):
            if 1 <= n <= total:
                pages = [n]
                exact = bool(pages_from_names(q))
                break
    if not pages:
        pages = [1]
        exact = False
    doc.close()
    return {'pages': pages[:2], 'total': total, 'exact': exact, 'pdf': pdf}


# ---------------------------------------------------------------- 渲染
def render_page(rid, pno, dpi=DPI):
    """把原卷第 pno 页渲染成 PNG，返回缓存文件名；失败 None。"""
    _ensure()
    fn = '%d_p%d.png' % (rid, pno)
    path = os.path.join(CACHE, fn)
    if os.path.exists(path) and os.path.getsize(path) > 2000:
        return fn
    pdf = to_pdf(rid)
    if not pdf:
        return None
    try:
        import pymupdf
    except Exception:
        import fitz as pymupdf
    try:
        doc = pymupdf.open(pdf)
        if pno < 1 or pno > doc.page_count:
            doc.close()
            return None
        pix = doc[pno - 1].get_pixmap(dpi=dpi)
        pix.save(path)
        doc.close()
        return fn
    except Exception as e:
        print('[review_kit] 渲染失败 rid=%s p%d %s' % (rid, pno, e))
        return None


def thumbs(rid, dpi=48, maxpages=40):
    """整卷缩略图：给「页码不确定」的卷一个自己翻的机会"""
    pdf = to_pdf(rid)
    if not pdf:
        return []
    _ensure()
    out = []
    try:
        import pymupdf
    except Exception:
        import fitz as pymupdf
    try:
        doc = pymupdf.open(pdf)
    except Exception:
        return []
    n = min(doc.page_count, maxpages)
    for i in range(1, n + 1):
        fn = '%d_t%d.png' % (rid, i)
        path = os.path.join(CACHE, fn)
        if not (os.path.exists(path) and os.path.getsize(path) > 1000):
            try:
                doc[i - 1].get_pixmap(dpi=dpi).save(path)
            except Exception:
                continue
        out.append(fn)
    doc.close()
    return out


# ---------------------------------------------------------------- 卷信息
_SRC_CACHE = {}


def _row(rid):
    if rid in _SRC_CACHE:
        return _SRC_CACHE[rid]
    import sqlite3
    c = sqlite3.connect(os.path.join(DATA, 'app.db'), timeout=60)
    c.row_factory = sqlite3.Row
    try:
        r = c.execute('SELECT id,name,path,ext,subject,grade,question_count,answer_count FROM resources WHERE id=?',
                      (rid,)).fetchone()
    except Exception:
        r = None
    finally:
        c.close()
    _SRC_CACHE[rid] = dict(r) if r else {}
    return _SRC_CACHE[rid]


def _source_path(rid):
    return _row(rid).get('path')


def source_name(rid):
    r = _row(rid)
    return r.get('name') or '', r.get('subject') or '', r.get('grade') or ''


def sibling_answersheets(rid, name, limit=6):
    """找同源答案卷：卷名去掉版本后缀后的主干相同，且带答案。选哪个由老师定。"""
    import sqlite3
    if not name:
        return []
    key = re.sub(u'（[^）]*版）|\\([^)]*版\\)|（含答案）|（答案）', '', name)
    key = os.path.splitext(key)[0][:14]
    if len(key) < 6:
        return []
    c = sqlite3.connect(os.path.join(DATA, 'app.db'), timeout=60)
    c.row_factory = sqlite3.Row
    try:
        rows = c.execute(
            "SELECT id,name,answer_count,question_count,parse_status FROM resources "
            "WHERE id<>? AND name LIKE ? AND (answer_count>0 OR name LIKE '%答案%' OR name LIKE '%解析%') "
            "ORDER BY answer_count DESC LIMIT ?", (rid, '%' + key + '%', limit)).fetchall()
    except Exception:
        rows = []
    finally:
        c.close()
    return [dict(r) for r in rows]


# ---------------------------------------------------------------- 从原卷补选项
_OPT_LBL = re.compile(u'(?<![A-Za-z])[ABCD][．.、]')
_NEXT_NO = re.compile(u'(?<![0-9])[0-9]{1,2}．')


_OPT_CACHE = {}


def options_from_pdf(q):
    """带内存缓存的入口：同一题反复渲染页面时不再重读 PDF。"""
    key = q.get('id') or (q.get('resource_id'), (q.get('stem') or '')[:20])
    if key in _OPT_CACHE:
        return _OPT_CACHE[key]
    r = _options_from_pdf(q)
    _OPT_CACHE[key] = r
    return r


def _options_from_pdf(q):
    """R07 用：题干后面那四个 A．/B．/C．/D．如果卷面是文字，就从 PDF 文本层抄回来。

    返回 {'options': [a,b,c,d], 'page': n} 或 {'options': None, 'why': 原因}
    —— 抄不干净一律 None，绝不半截写库。
    """
    rid = q.get('resource_id')
    pdf = to_pdf(rid)
    if not pdf:
        return {'options': None, 'why': '没有原卷 PDF'}
    try:
        import pymupdf
    except Exception:
        import fitz as pymupdf
    loc = locate(q)
    pages = [p for p in (loc.get('pages') or []) if p]
    if not pages:
        return {'options': None, 'why': '页码没定位到'}
    stem = _norm(q.get('stem'))
    doc = pymupdf.open(pdf)
    try:
        txt = '\n'.join(doc[p - 1].get_text() for p in pages if p <= doc.page_count)
    finally:
        doc.close()
    nt = _norm(txt)
    pos = -1
    for L in (30, 20, 12, 8):
        k = stem[:L]
        if len(k) >= 6 and nt.find(k) >= 0:
            pos = nt.find(k)
            break
    if pos < 0:
        return {'options': None, 'why': '文本层里没找到题干'}
    seg = nt[pos + 6:pos + 900]
    ms = [m for m in _OPT_LBL.finditer(seg)]
    seq = []
    for m in ms:
        ch = m.group(0)[0]
        if seq and ch in [c for _, _, c in seq]:
            continue
        if seq and ord(ch) != ord(seq[-1][2]) + 1:
            if ch != 'A':
                continue
            seq = []
        seq.append((m.start(), m.end(), ch))
        if len(seq) == 4:
            break
    if len(seq) < 4:
        return {'options': None, 'why': '卷面文本层里 A–D 不齐（选项可能是图）'}
    opts = []
    for i in range(4):
        st = seq[i][1]
        en = seq[i + 1][0] if i < 3 else len(seg)
        body = _clean_opt(seg[st:en])
        if not body:
            return {'options': None, 'why': '第 %s 项在文本层是空的（多半是公式图）' % 'ABCD'[i]}
        opts.append(body)
    # 分数量级被压扁时（如 1/6 抽成「16」）会连着出现两三个纯数字短段，这种不许写库
    if sum(1 for o in opts if len(o) <= 3 and re.fullmatch(u'[0-9]+', o)) >= 2:
        return {'options': None, 'why': '选项像是分数/公式图被压成数字，抽出来不可信'}
    # 公式图残渣：一段里只有字母和括号，没有汉字也没有数学符号（分式/根式被拆成乱码）
    if any(_looks_garbage(o) for o in opts):
        return {'options': None, 'why': '有一项是公式图被拆成的字母乱码，不能写库'}
    # 数字组类选项（勾股数这种）四段个数应一致，缺一个数说明被公式图截断了
    if all(re.fullmatch(u'[0-9，,；;．.° ]+', o) for o in opts):
        cnts = [len(re.findall(u'[0-9]+', o)) for o in opts]
        if len(set(cnts)) > 1:
            return {'options': None, 'why': '数字组选项各段个数不一致，被截断了'}
    if any(len(o) > 90 for o in opts):
        return {'options': None, 'why': '有一项过长（把下一题吞进来了）'}
    if any('【IMG' in o for o in opts):
        return {'options': None, 'why': '选项里夹着图片标记'}
    return {'options': opts, 'page': pages[0], 'why': ''}


def _looks_garbage(o):
    if re.search(u'[\\u4e00-\\u9fa5]', o):
        return False
    if re.search(u'[＋－×÷√°∠≤≥＞＜＝~～π]', o):
        return False
    return len(re.findall(u'[A-Za-z]', o)) >= 6


# ---------------------------------------------------------------- 本题区域裁剪
_IMG_STRIP = re.compile(u'【(?:IMG|FIG)[^】]*】')
_LINE_NO = re.compile(u'^\\s*(\\d{1,3})\\s*[．.、]\\s*')
_BIG_NO = re.compile(u'^\\s*[一二三四五六七八九十]\\s*[、．.]\\s*')


def _seq_of(q):
    """该题在原卷的题号：优先 src_seq（解析时的原卷序号），退 seq"""
    import sqlite3
    try:
        c = sqlite3.connect(os.path.join(DATA, 'app.db'), timeout=60)
        r = c.execute('SELECT src_seq, seq FROM questions WHERE id=?', (q.get('id'),)).fetchone()
        c.close()
        if r and (r[0] or r[1]):
            return int(r[0] or r[1])
    except Exception:
        pass
    try:
        return int(q.get('src_seq') or q.get('seq') or 0)
    except Exception:
        return 0


def _page_blocks(page):
    """该页所有文本行的 (y0, x0, x1, text)，按 y 排序；双栏时两栏混在一起"""
    out = []
    d = page.get_text('dict')
    for b in d.get('blocks', []):
        if b.get('type') != 0:
            continue
        for ln in b.get('lines', []):
            txt = ''.join(s.get('text') or '' for s in ln.get('spans', []))
            if not txt.strip():
                continue
            x0, y0, x1, y1 = ln['bbox']
            out.append((float(y0), float(x0), float(x1), float(y1), txt))
    out.sort(key=lambda t: (t[0], t[1]))
    return out


def locate_box(q, pad=5.0):
    """按题号把本题在原卷上的区域切出来。

    返回 {'page': n, 'rect': (x0,y0,x1,y1), 'exact': bool, 'how': 'seq'|'text'|''} 或 None。
    找不到题号时退到「按题干文本定位所在行附近」，再不行返回 None（调用方退回整页）。
    """
    pdf = to_pdf(q.get('resource_id'))
    if not pdf:
        return None
    try:
        import pymupdf
    except Exception:
        import fitz as pymupdf
    try:
        doc = pymupdf.open(pdf)
    except Exception:
        return None
    seq = _seq_of(q)
    head = _norm(_IMG_STRIP.sub(u'', q.get('stem') or u''))[:14]
    try:
        for i in range(doc.page_count):
            page = doc[i]
            W, H = page.rect.width, page.rect.height
            blocks = _page_blocks(page)
            if not blocks:
                continue
            # 1) 题号锚定：只在页面上部 8% 以下找，避开页眉的「1．注意事项」
            anchor = None; top = None; how = ''
            if seq:
                for k, (y0, x0, x1, y1, t) in enumerate(blocks):
                    if y0 < H * 0.08:
                        continue
                    m = _LINE_NO.match(t)
                    if m and int(m.group(1)) == seq:
                        anchor = k; top = (x0, y0, x1, y1); how = 'seq'
                        break
            # 2) 题号在文本层没有（被做成图片）时，按题干文字所在行锚定
            if anchor is None and len(head) >= 6:
                acc = u''
                ends = []
                for k, (y0, x0, x1, y1, t) in enumerate(blocks):
                    acc += _norm(t)
                    ends.append(len(acc))
                    if head[:8] in acc:
                        break
                if head[:8] in acc:
                    pos = acc.find(head[:8])
                    k = 0
                    for j, e in enumerate(ends):
                        if e > pos:
                            k = j
                            break
                    y0, x0, x1, y1, t = blocks[k]
                    anchor = k; top = (x0, y0, x1, y1); how = 'text'
            if anchor is None:
                continue
            # 2) 下界：同页后续第一个「另一题号」或「一、二、三…」大题标题行
            bottom = None
            for y0, x0, x1, y1, t in blocks[anchor + 1:]:
                m = _LINE_NO.match(t) or _BIG_NO.match(t)
                if not m:
                    continue
                if seq and _LINE_NO.match(t) and int(_LINE_NO.match(t).group(1)) == seq:
                    continue
                if y0 > top[1] + 4:
                    bottom = y0
                    break
            if bottom is None:
                # 下面没有别的题号行（题号是图片时常见）：用「题干之后的全部插图」下缘兜底
                img_bottom = 0.0
                try:
                    for b in page.get_text('dict').get('blocks', []):
                        if b.get('type') != 1:
                            continue
                        bb = b['bbox']
                        if float(bb[1]) > top[3] - 2 and float(bb[3]) < H * 0.96:
                            img_bottom = max(img_bottom, float(bb[3]))
                except Exception:
                    pass
                if img_bottom:
                    bottom = img_bottom + pad * 2
            y0 = max(0.0, top[1] - pad)
            y1 = min(H, (bottom if bottom else H * 0.96) - 2)
            # 只处理「跨过下一题题号行」的图（这种确定属于下一题），
            # 并用「本题最后一行正文」兜底，绝不切掉本题自己的文字和插图
            try:
                d = page.get_text('dict')
                for b in d.get('blocks', []):
                    if b.get('type') != 1:
                        continue
                    iy0, iy1 = float(b['bbox'][1]), float(b['bbox'][3])
                    if iy0 < y1 and iy1 > y1 + 1:
                        y1 = max(y0 + 12, iy0 - 1)
            except Exception:
                pass
            last_text = 0.0
            limit_y = bottom if bottom else H * 0.96
            for yy0, xx0, xx1, yy1, t in blocks:
                if yy0 >= y0 - 1 and yy0 < limit_y:      # 只算本题范围内的正文行
                    last_text = max(last_text, yy1)
            if last_text:
                y1 = min(H, max(y1, last_text + pad))
            if y1 - y0 < 12:
                y1 = min(H, y0 + 40)
            # 3) 左右：横向一律取页面左右边距内的整宽。
            #    只按「文字块 x 范围」会在选项或插图是图片时把右半切掉（如 A/C 在左、B/D 图在右）。
            #    宁可多带一列旁栏，也不把本题自己的图切掉。
            x0, x1 = 34.0, W - 34.0
            exact = (how == 'seq')
            # 兜底：裁出来几乎空白（只有一行正文、范围内也没有图）说明本题的算式/插图
            # 在相邻页或被排版挤开，这种一行字的小图对老师没用，直接退回整页
            n_txt = sum(1 for yy0, xx0, xx1, yy1, t in blocks if yy0 >= y0 - 1 and yy1 <= y1 + 1)
            n_img = 0
            try:
                for b in page.get_text('dict').get('blocks', []):
                    if b.get('type') == 1 and float(b['bbox'][1]) >= y0 - 1 and float(b['bbox'][3]) <= y1 + 1:
                        n_img += 1
            except Exception:
                pass
            if n_txt <= 1 and n_img == 0:
                return None
            return {'page': i + 1, 'rect': (x0, y0, x1, y1), 'exact': exact, 'how': how}
        return None
    finally:
        doc.close()


BOX_CACHE = {}


def render_crop(rid, q, dpi=160):
    """本题区域渲染成小图，返回缓存文件名；失败 None（调用方退整页）"""
    _ensure()
    fn = '%d_q%d.png' % (rid, q.get('id') or 0)
    path = os.path.join(CACHE, fn)
    box = locate_box(q)
    BOX_CACHE[q.get('id')] = box
    if not box:
        return None
    if os.path.exists(path) and os.path.getsize(path) > 1500:
        return fn
    pdf = to_pdf(rid)
    if not pdf:
        return None
    try:
        import pymupdf
    except Exception:
        import fitz as pymupdf
    try:
        doc = pymupdf.open(pdf)
        page = doc[box['page'] - 1]
        clip = pymupdf.Rect(*box['rect'])
        pix = page.get_pixmap(dpi=dpi, clip=clip)
        pix.save(path)
        doc.close()
        return fn if os.path.getsize(path) > 800 else None
    except Exception as e:
        print('[review_kit] 裁剪失败 rid=%s q=%s %s' % (rid, q.get('id'), e))
        return None


def _clean_opt(body):
    """把一段选项清洗成一行：去掉【答案】之后、解析之后、下一个题号之后，收掉空白。"""
    s = re.sub(u'【答案】.*$', '', body)
    s = re.sub(u'答案[:：].*$', '', s)
    s = re.sub(u'解析[:：].*$', '', s)
    s = re.sub(u'第[0-9]+页.*$', '', s)
    m = re.search(u'(?<![0-9])[0-9]{1,3}[．.](?=[^0-9])', s)
    if m:
        s = s[:m.start()]
    s = re.sub(u'\\s+', '', s)
    return s.strip(u'．.、,，;；:：')

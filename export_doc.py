# -*- coding: utf-8 -*-
"""把题库里的题导出成可打印的 Word 试卷（学生版 / 答案版）"""
import os
import re
import json
import uuid
import threading
import datetime

from docx import Document
from docx.shared import Pt, Cm, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml.ns import qn

import config

DATA_DIR = config.DATA_DIR
MEDIA_DIR = os.path.join(DATA_DIR, 'media')
OUT_DIR = os.path.join(DATA_DIR, 'export')

TYPE_ORDER = [('choice', '选择题'), ('multi', '多选题'), ('judge', '判断题'),
              ('fill', '填空题'), ('solve', '解答题')]
CN_NUM = '一二三四五六七八九十'

IMG_RE = re.compile(r'【IMG:([^】]+)】')
WATERMARK_RE = re.compile(r'学科网[（(]?\s*ZXXK\.?COM\s*[）)]?\s*版权[所一]有|ZXXK\.COM|学科网')
SUP_RE = re.compile(r'([A-Za-z\)）])\s?2(?![0-9])')


def _s(v, default=''):
    return v if v is not None else default


def _json(v):
    if isinstance(v, (list, tuple)):
        return list(v)
    try:
        return json.loads(v or '[]')
    except Exception:
        return []


def _clean(text):
    text = WATERMARK_RE.sub('', text or '')
    text = text.replace('*', '×').replace('\r', '').replace('\u3000', ' ')
    text = re.sub(r'[ \t]{2,}', ' ', text)
    return text.strip()


def _pretty(text):
    """把 OCR 出的 x2、(x-1)2 这类平方转成上标，排版更像试卷"""
    text = _clean(text)
    text = SUP_RE.sub(lambda m: m.group(1) + '²', text)
    return text


SOLUTION_RE = re.compile(r'【\d*\s*题?\s*(?:参考)?答案】|【\d*\s*题?\s*(?:分析|解答|详解|点睛|点评|小问|解析)】'
                         r'|【(?:分析|解答|详解|点睛|点评|小问|解析)】|故答案为[：:]|答案[：:]')
CACHE_DIR = os.path.join(DATA_DIR, 'cache')
_IMG_LOCK = threading.Lock()   # 图片缓存生成/裁剪串行化，防并发写坏同一张 png
SCORE_CLAIM_RE = re.compile(r'[\s·•|｜]*满分\s*[：:]?\s*\d+(?:\.\d+)?\s*分')
COUNT_CLAIM_RE = re.compile(r'共\s*\d+\s*题')


def _fmt_score(v):
    """分值显示：整数不带 .0，小数保留 1 位。"""
    s = '%.1f' % float(v)
    return s[:-2] if s.endswith('.0') else s


def _score_value(v):
    """把题目分值转成 float；空/非法/0/负数一律视为未标分值，避免汇总炸掉或把 0 分当满分。"""
    if v is None or v == '':
        return None
    try:
        x = float(v)
    except (TypeError, ValueError):
        return None
    if x != x or x in (float('inf'), float('-inf')) or x <= 0:
        return None
    return x


def score_summary(qs):
    """按实际题目分值汇总，学生版/答案版共用同一口径。
    返回 {count, total, scored, unscored}：total 只累计 >0 的分值，
    unscored 统计缺分值/0 分/非法分值，供文案明确提示而不是写成「满分 0 分」。"""
    qs = list(qs or [])
    total = 0.0
    unscored = 0
    for q in qs:
        v = _score_value(q.get('score') if hasattr(q, 'get') else None)
        if v is None:
            unscored += 1
        else:
            total += v
    return {'count': len(qs), 'total': round(total, 1),
            'scored': len(qs) - unscored, 'unscored': unscored}


def _normalize_subtitle(subtitle, total, count=None):
    """把调用方传入的 subtitle 与实际题量/分值和对齐。
    历史调用方（如 redeem.py）会写死「满分 100 分」；剔除/缺题后必须改成实际分值，
    没有可用分值则去掉这句，避免正文「本卷共 N 题，满分 X 分」与副标题互相矛盾。"""
    text = subtitle or ''
    if not text:
        return text
    if SCORE_CLAIM_RE.search(text):
        if total and total > 0:
            text = SCORE_CLAIM_RE.sub(' · 满分 %s 分' % _fmt_score(total), text)
        else:
            text = SCORE_CLAIM_RE.sub('', text)
    text = re.sub(r'\s*[·•|｜]\s*(?=[·•|｜]|$)', '', text)
    text = re.sub(r'^\s*[·•|｜]\s*', '', text).strip()
    if count is not None and COUNT_CLAIM_RE.search(text):
        text = COUNT_CLAIM_RE.sub('共 %d 题' % count, text)
    return text


def _summary_line(qs, summary=None, skipped=0):
    """试卷正文开头的题量/满分说明；缺题、未标分值、0 分都给明确提示。"""
    summary = summary or score_summary(qs)
    n = summary['count']
    if n == 0:
        s = '本卷暂无可用题目'
        if skipped:
            s += '（已跳过 %d 道题干缺失题）' % skipped
        return s + '。'
    s = '本卷共 %d 题' % n
    if skipped:
        s += '（已跳过 %d 道题干缺失题）' % skipped
    if summary['total'] > 0:
        s += '，满分 %s 分' % _fmt_score(summary['total'])
        if summary['unscored']:
            s += '（其中 %d 道题未标分值，未计入满分）' % summary['unscored']
    else:
        s += '，题目暂未标注分值，未统计满分'
    return s + '。'


def _strip_solution(text):
    """解析版 PDF 常把【分析】【解答】混进题干，导学生版时切掉（与题库清洗共用一套规则）"""
    try:
        import qclean
        head, tail = qclean.split_solution(text)
        if tail:
            return head
    except Exception:
        pass
    m = SOLUTION_RE.search(text or '')
    if m and m.start() > 8:
        return text[:m.start()].rstrip(' ；;，,。')
    return text


def _flat_png(path):
    """透明底图片压到白底，避免 Word 2007 里显示成黑块。
    多个买家同时出卷会同时处理同一张图，先写临时文件再原子替换，
    否则有人读到写了一半的 png（Pillow 在 C 层直接崩）。"""
    try:
        from PIL import Image
        if os.path.splitext(str(path))[1].lower() in ('.wmf', '.emf'):
            return path
        with _IMG_LOCK:
            im = Image.open(path)
            if im.mode in ('RGBA', 'LA') or (im.mode == 'P' and 'transparency' in im.info):
                base = os.path.basename(path)
                os.makedirs(CACHE_DIR, exist_ok=True)
                out = os.path.join(CACHE_DIR, 'print_' + os.path.splitext(base)[0] + '.png')
                if not os.path.exists(out):
                    bg = Image.new('RGB', im.size, (255, 255, 255))
                    im2 = im.convert('RGBA')
                    bg.paste(im2, mask=im2.split()[-1])
                    tmp = '%s.%s.tmp' % (out, uuid.uuid4().hex[:8])
                    bg.save(tmp, format='PNG')
                    os.replace(tmp, out)
                return out
    except Exception:
        pass
    return path


def _to_png_cache(path):
    """把 tiff/tif/gif/bmp 等非标位图统一转成 RGB png 缓存，避免 Word 嵌 CMYK tiff 发黑/不显示。
    已是 png/jpg/jpeg 直接返回原路径。"""
    ext = os.path.splitext(str(path))[1].lower()
    if ext in ('.png', '.jpg', '.jpeg'):
        return path
    try:
        from PIL import Image
        base = os.path.splitext(os.path.basename(path))[0]
        os.makedirs(CACHE_DIR, exist_ok=True)
        out = os.path.join(CACHE_DIR, 'rgb_' + base + '.png')
        if os.path.exists(out) and os.path.getmtime(out) >= os.path.getmtime(path):
            return out
        with _IMG_LOCK:
            im = Image.open(path)
            if im.mode in ('CMYK', 'P', 'LA'):
                im = im.convert('RGB')
            elif im.mode == 'RGBA':
                bg = Image.new('RGB', im.size, (255, 255, 255))
                bg.paste(im, mask=im.split()[-1])
                im = bg
            else:
                im = im.convert('RGB')
            tmp = '%s.%s.tmp' % (out, uuid.uuid4().hex[:8])
            im.save(tmp, format='PNG')
            os.replace(tmp, out)
        return out
    except Exception:
        return path


def _trim_png(path):
    """裁掉四周白边，避免图片带着大片空白把版面撑开"""
    try:
        from PIL import Image, ImageChops
        if os.path.splitext(str(path))[1].lower() in ('.wmf', '.emf'):
            return path
        with _IMG_LOCK:
            im = Image.open(path).convert('RGB')
            base = os.path.basename(path)
            os.makedirs(CACHE_DIR, exist_ok=True)
            out = os.path.join(CACHE_DIR, 'trim_' + os.path.splitext(base)[0] + '.png')
            if os.path.exists(out) and os.path.getmtime(out) >= os.path.getmtime(path):
                return out
            bg = Image.new('RGB', im.size, (255, 255, 255))
            diff = ImageChops.difference(im, bg).convert('L')
            box = diff.point(lambda p: 255 if p > 18 else 0).getbbox()
            if not box:
                return path
            w0, h0 = im.size
            pad = 2
            box = (max(0, box[0] - pad), max(0, box[1] - pad), min(w0, box[2] + pad), min(h0, box[3] + pad))
            tmp = '%s.%s.tmp' % (out, uuid.uuid4().hex[:8])
            im.crop(box).save(tmp, format='PNG')
            os.replace(tmp, out)
            return out
    except Exception:
        return path


def _img_map(q):
    """{基名: 绝对路径}，把 stem/option 里的 【IMG:xxx.wmf】 对到实际的 png。
    wmf/emf 一律不进：Pillow 在 Windows 上要通过 WIC(COM) 解码它们，
    多线程同时解会把进程带崩（combase.dll 0xc0000005）。"""
    rid = _s(q.get('resource_id'))
    m = {}
    for fn in _json(q.get('images')):
        if os.path.splitext(str(fn))[1].lower() in ('.wmf', '.emf'):
            continue
        p = os.path.join(MEDIA_DIR, str(rid), fn)
        if os.path.exists(p) and os.path.getsize(p) < 4 * 1024 * 1024:
            m[os.path.splitext(fn)[0].lower()] = _flat_png(p)
    return m


def _office_obj(rid, fn):
    """这张 png 是不是 MathType/Word 公式对象：media/rid 下存在同名 .wmf/.emf。
    与 imgkind.kind 的自动探测口径一致；几何/坐标系位图是插入的位图，不带同名 wmf。"""
    base = os.path.splitext(fn or '')[0]
    d = os.path.join(MEDIA_DIR, str(rid))
    return (os.path.exists(os.path.join(d, base + '.wmf'))
            or os.path.exists(os.path.join(d, base + '.emf')))


def _resolve_img(rid, fn, imap):
    """imap 优先；落空时按 rid+基名在 media 目录兜底找 png/jpg。
    标记为 wmf/emf 时取同名 png 位图（公式对象的栅格化副本）；
    images 字段漏列、但盘上有文件的图在此归位。找不到返回 None。"""
    base = os.path.splitext(fn or '')[0].lower()
    p = imap.get(base)
    if p and os.path.exists(p):
        return p
    d = os.path.join(MEDIA_DIR, str(rid))
    for ext in ('.png', '.jpg', '.jpeg', '.gif', '.bmp', '.tiff', '.tif'):
        cand = os.path.join(d, base + ext)
        if os.path.exists(cand):
            return cand
    return None


def _skip_img(path):
    """过滤水印条/黑块/空白横幅。
    旧判据只按宽高比 >6.0 一刀切，会把横长公式（根式/角度/面积等式，6.25~14:1）
    连同水印一起吞掉（#1080059/#1080060 的 9 张解析等式图在 Word 静默消失）。
    现复用 imgkind 分级口径，仅判定为 hide（机构水印/黑块/空白条）才跳过；
    office 公式对象（同名 wmf/emf 在盘）imgkind 直接归 eq，不进宽条过滤。"""
    if os.path.splitext(str(path))[1].lower() in ('.wmf', '.emf'):
        return True
    try:
        import imgkind
        return imgkind.kind(path) == 'hide'
    except Exception:
        return False


def imgsize_try(rid, fn):
    try:
        import imgsize
        return imgsize.size_of(rid, fn)
    except Exception:
        return None


def ratio_fig(w, h):
    """看着像“实体图/几何图”而不是公式：不太扁、面积够大"""
    if not (w and h):
        return False
    ar = float(w) / float(h)
    return 0.55 <= ar <= 2.4 and w * h >= 9000


def _inline_kw(path, marker='', real=None, inline=False, office=False):
    """优先用原卷里的真实排版尺寸；取不到再按图片内容分级估算。
    inline=True（选项内的图）：按行内式子给小尺寸，不走题干实体图的大图档，
    也不独占段落——选项里的根式/分式/等式被误判成 fig 时不会撑成半屏。"""
    if inline:
        try:
            from PIL import Image
            w, h = Image.open(path).size
        except Exception:
            w = h = 0
        if not (w and h):
            return dict(height=Cm(0.45)), False
        ratio = float(w) / float(h)
        # 真几何/装置/坐标图：非公式对象、面积与比例达标、kind 判 fig。
        # 公式/符号/短标签（eq/hide）不放大，维持行内小档，避免根式分式撑成半屏。
        kind = None
        if not office:
            try:
                import imgkind
                kind = imgkind.kind(path, office=False)
            except Exception:
                kind = None
        is_fig = (not office) and ratio_fig(w, h) and kind == 'fig'
        if is_fig:
            if ratio < 0.6:
                hcm, wmax = 2.50, 3.4
            elif ratio < 1.2:
                hcm, wmax = 2.30, 4.0
            else:
                hcm, wmax = 1.50, 5.6
        else:
            wmax = 3.2
            if ratio < 0.6:
                hcm = 1.70
            elif ratio < 1.2:
                hcm = 1.15
            else:
                hcm = 0.55
        wcm = hcm * ratio
        if wcm > wmax:
            wcm = wmax
            hcm = wcm / ratio
        return dict(width=Cm(wcm), height=Cm(hcm)), False
    ext = os.path.splitext(marker or path)[1].lower()
    if office is None:
        office = ext in ('.wmf', '.emf')
    if real:
        wcm, hcm = real
        if ext in ('.wmf', '.emf') and hcm > 1.1:
            real = None          # 公式对象偶尔被撑大，交回启发式
        elif 0.3 <= hcm <= 9.5 and 0.3 <= wcm <= 16:
            sc = min(1.0, 9.0 / wcm, 7.2 / hcm)   # 原卷图常偏大，压到半栏宽，省页数
            wcm, hcm = wcm * sc, hcm * sc
            block = hcm >= 1.9
            width = min(wcm, 9.0)
            height = min(hcm, 7.2)
            if width / height > 6:
                block = True
            return dict(width=Cm(width), height=Cm(height)), block
    try:
        import imgkind
        k = imgkind.kind(path, office=office)
    except Exception:
        k = 'eq'
    try:
        from PIL import Image
        w, h = Image.open(path).size
    except Exception:
        w = h = 0
    if k in ('fig', 'wide') and w and h:
        width = 6.2
        height = width * h / float(w)
        if height > 7.5:
            height = 7.5
            width = height * w / float(h)
        if width < 3.2:      # 窄高图别缩得太细
            width = 3.2
            height = min(7.5, width * h / float(w))
        return dict(width=Cm(width), height=Cm(height)), True
    if k in ('hide',):
        return None, False
    if not (w and h):
        return dict(height=Cm(0.45)), False
    # 非公式对象且形状接近实体图：按像素推尺寸（按约150dpi），保证图看得清
    if not office and ratio_fig(w, h):
        width = min(6.2, max(2.4, w / 150.0 * 2.54))
        height = width * h / float(w)
        if height > 7.5:
            height = 7.5
            width = height * w / float(h)
        return dict(width=Cm(width), height=Cm(height)), height >= 1.9
    # 公式/符号图：一律跟正文同高，避免个别公式被放大成大字
    ratio = float(w) / float(h)
    height = 0.42 if ratio >= 2.0 else 0.5
    width = height * ratio
    if width > 5.0:
        width = 5.0
        height = width / ratio
    width = max(width, 0.18)
    return dict(width=Cm(width), height=Cm(height)), False


def _flow(p, text, imap, size=Pt(10.5), rid=None, inline=False):
    """把带 【IMG:..】 的文本按顺序写进段落，图片就地插在文字中间。
    inline=True 用于选项内图片：行内小尺寸、不独占段落。"""
    # 先保护【IMG:...】标记：上标/水印清洗不得改写里面的文件名（如 p2_1 被误转 p²_1）
    stash = []
    def _keep(m):
        stash.append(m.group(0))
        return '\x00%d\x00' % (len(stash) - 1)
    text = IMG_RE.sub(_keep, text)
    text = _pretty(text)
    for i, mm in enumerate(stash):
        text = text.replace('\x00%d\x00' % i, mm)
    pos = 0
    for mm in IMG_RE.finditer(text):
        seg = text[pos:mm.start()]
        if seg.strip():
            p.add_run(seg).font.size = size
        path = _resolve_img(rid, mm.group(1), imap)
        if path and not _skip_img(path):
            path = _to_png_cache(_trim_png(_flat_png(path)))
            try:
                real = None
                if rid:
                    try:
                        import imgsize
                        real = imgsize.size_of(rid, mm.group(1))
                    except Exception:
                        real = None
                off = _office_obj(rid, mm.group(1)) if rid else False
                kw, block = _inline_kw(path, mm.group(1), real, inline=inline, office=off)
                if kw:
                    if block:
                        p.add_run().add_break()
                    p.add_run().add_picture(path, **kw)
                    if block:
                        p.add_run().add_break()
            except Exception:
                pass
        elif not path:
            # 兜底仍找不到文件：对齐前端「〔缺图〕」占位，不再静默跳过
            miss = p.add_run('〔缺图〕')
            miss.font.size = size
            miss.font.color.rgb = RGBColor(0x99, 0x99, 0x99)
        pos = mm.end()
    tail = text[pos:]
    if tail.strip():
        p.add_run(tail).font.size = size


def _add_q(doc, no, q, with_answers=False, compact=False):
    imap = _img_map(q)
    rid = q.get('resource_id')
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(7)
    p.paragraph_format.space_after = Pt(2)
    p.paragraph_format.line_spacing = 1.3
    p.add_run('%d. ' % no).bold = True
    stem = _s(q.get('stem'))
    if not with_answers:
        stem = _strip_solution(stem)
    _flow(p, stem, imap, rid=rid)

    opts = _json(q.get('options'))
    has_img_opt = any(IMG_RE.search(o or '') for o in opts)
    if compact and opts and not has_img_opt and len(opts) <= 6:
        # 选项横排：短的 4 个一行，长的 2 个一行，省一半页数
        otexts = [(_strip_solution(o) if not with_answers else o) for o in opts]
        total = sum(len(str(o)) for o in otexts)
        per = 4 if total <= 48 else 2
        for start in range(0, len(otexts), per):
            op = doc.add_paragraph()
            op.paragraph_format.left_indent = Cm(0.74)
            op.paragraph_format.space_after = Pt(1)
            for i in range(start, min(start + per, len(otexts))):
                if i > start:
                    op.add_run('　　')
                op.add_run('%s．%s' % ('ABCDEFGH'[i], otexts[i]))
    else:
        for i, o in enumerate(opts):
            if i >= len('ABCDEFGH'):
                break
            op = doc.add_paragraph()
            op.paragraph_format.left_indent = Cm(0.74)
            op.paragraph_format.space_after = Pt(1)
            op.add_run('%s．' % 'ABCDEFGH'[i])
            _flow(op, _strip_solution(o) if not with_answers else o, imap, rid=rid, inline=True)

    # 题干和选项里没有被引用的图，只在整题没有任何内嵌图、且像题图（近方形）时补上
    has_marker = bool(IMG_RE.search(stem or '')) or any(IMG_RE.search(o or '') for o in opts)
    want_fig = ('如图' in (stem or '')) or ('图' in (stem or '')[:120])
    if not has_marker:
        added = 0
        for fn in _json(q.get('images')):
            if added >= 3:
                break
            path = os.path.join(MEDIA_DIR, str(_s(q.get('resource_id'))), fn)
            if not os.path.exists(path) or _skip_img(path):
                continue
            try:
                from PIL import Image
                w, h = Image.open(path).size
                ratio = float(w) / float(h or 1)
            except Exception:
                continue
            if not (0.4 <= ratio <= 3.2):
                continue
            path = _trim_png(_flat_png(path))
            try:
                ip = doc.add_paragraph()
                ip.paragraph_format.left_indent = Cm(0.74)
                kw, _blk = _inline_kw(path, fn, imgsize_try(rid, fn))
                ip.add_run().add_picture(path, **(kw or dict(width=Cm(5.2))))
                added += 1
            except Exception:
                continue

    if q.get('qtype') == 'fill':
        blank = doc.add_paragraph()
        blank.paragraph_format.space_after = Pt(2)
    elif q.get('qtype') == 'solve':
        for _ in range(2):
            doc.add_paragraph(' ')


def _add_answer(doc, no, q):
    imap = _img_map(q)
    rid = q.get('resource_id')
    ans = _s(q.get('answer')) or '（未录入答案）'
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(5)
    p.paragraph_format.line_spacing = 1.3
    p.add_run('%d. ' % no).bold = True
    _flow(p, ans[:800], imap, size=Pt(10), rid=rid)
    ana = _s(q.get('analysis'))
    if ana and len(ana) > len(ans):
        ap = doc.add_paragraph()
        ap.paragraph_format.left_indent = Cm(0.74)
        ap.paragraph_format.line_spacing = 1.3
        r0 = ap.add_run('解析：')
        r0.font.size = Pt(9)
        r0.font.color.rgb = RGBColor(0x59, 0x59, 0x59)
        _flow(ap, ana[:800], imap, size=Pt(9), rid=rid)


def _eastasia(elem, font):
    """给样式或 run 的字体加中文字体名"""
    rPr = elem.get_or_add_rPr()
    rPr.get_or_add_rFonts().set(qn('w:eastAsia'), font)


def _setup_font(doc):
    st = doc.styles['Normal']
    st.font.name = '宋体'
    st.font.size = Pt(10.5)
    _eastasia(st.element, '宋体')


def _page_footer(doc):
    """页脚居中显示「第 N 页」，方便打印装订"""
    from docx.oxml import OxmlElement
    for s in doc.sections:
        p = s.footer.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.add_run('第 ').font.size = Pt(9)
        r = p.add_run()
        b = OxmlElement('w:fldChar')
        b.set(qn('w:fldCharType'), 'begin')
        it = OxmlElement('w:instrText')
        it.set(qn('xml:space'), 'preserve')
        it.text = ' PAGE '
        e = OxmlElement('w:fldChar')
        e.set(qn('w:fldCharType'), 'end')
        r._r.append(b)
        r._r.append(it)
        r._r.append(e)
        p.add_run(' 页').font.size = Pt(9)


def build(qs, title, with_answers=False, subtitle='', note='', order=None, compact=False):
    """生成 Word，返回文件绝对路径"""
    os.makedirs(OUT_DIR, exist_ok=True)
    raw_qs = list(qs or [])
    qs = [q for q in raw_qs if not (q.get('stem') or '').startswith('（题干缺失')]
    skipped = len(raw_qs) - len(qs)
    score = score_summary(qs)
    subtitle = _normalize_subtitle(subtitle, score['total'], score['count'])
    doc = Document()
    _setup_font(doc)
    for s in doc.sections:
        s.top_margin = Cm(1.8)
        s.bottom_margin = Cm(1.8)
        s.left_margin = Cm(1.8)
        s.right_margin = Cm(1.8)

    t = doc.add_paragraph()
    t.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = t.add_run(title)
    r.bold = True
    r.font.size = Pt(16)
    r.font.name = '黑体'
    _eastasia(r._element, '黑体')

    if subtitle:
        sp = doc.add_paragraph()
        sp.alignment = WD_ALIGN_PARAGRAPH.CENTER
        sr = sp.add_run(subtitle)
        sr.font.size = Pt(9.5)

    head = doc.add_paragraph()
    head.alignment = WD_ALIGN_PARAGRAPH.CENTER
    head.add_run('姓名：____________　　年级班级：____________　　日期：____________　　得分：________').font.size = Pt(10)

    if note:
        np_ = doc.add_paragraph()
        np_.add_run('说明：' + note).font.size = Pt(9)

    info = doc.add_paragraph()
    info.add_run(_summary_line(qs, score, skipped)).font.size = Pt(9.5)

    n = 0
    groups = []
    for key, name in (order or TYPE_ORDER):
        items = [q for q in qs if (q.get('kind') or q.get('qtype')) == key]
        if items:
            groups.append((name, items))
    for gi, (name, items) in enumerate(groups):
        h = doc.add_paragraph()
        h.paragraph_format.space_before = Pt(10)
        hr = h.add_run('%s、%s' % (CN_NUM[gi], name))
        hr.bold = True
        hr.font.size = Pt(11)
        for q in items:
            n += 1
            _add_q(doc, n, q, with_answers, compact)

    if with_answers:
        doc.add_page_break()
        ah = doc.add_paragraph()
        ah.alignment = WD_ALIGN_PARAGRAPH.CENTER
        ar = ah.add_run('参考答案与解析')
        ar.bold = True
        ar.font.size = Pt(14)
        ar.font.name = '黑体'
        _eastasia(ar._element, '黑体')
        n = 0
        for name, items in groups:
            for q in items:
                n += 1
                _add_answer(doc, n, q)

    _page_footer(doc)
    safe = re.sub(r'[\\/:*?"<>|\s]+', '_', title)[:48]
    # 秒级时间戳在同一秒被多个买家同时生成时会撞名，写出半截文件，
    # 于是有人下载到别人的卷子、zip 打包时 500。加随机后缀彻底隔开。
    stamp = datetime.datetime.now().strftime('%m%d%H%M%S') + '_' + uuid.uuid4().hex[:6]
    path = os.path.join(OUT_DIR, '%s_%s_%s.docx' % (safe, '答案版' if with_answers else '学生版', stamp))
    doc.save(path)
    return path


def cleanup(keep_hours=48):
    """清掉两天前的导出文件，避免堆满硬盘"""
    if not os.path.isdir(OUT_DIR):
        return
    now = datetime.datetime.now().timestamp()
    for fn in os.listdir(OUT_DIR):
        p = os.path.join(OUT_DIR, fn)
        try:
            if now - os.path.getmtime(p) > keep_hours * 3600:
                os.remove(p)
        except Exception:
            pass

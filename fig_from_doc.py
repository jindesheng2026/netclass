# -*- coding: utf-8 -*-
"""缺图回补：按题目在 PDF/doc 里的位置，把图形区域裁成 PNG 绑回题。

用法：
  python fig_from_doc.py <rid>            # 只看，不写库
  python fig_from_doc.py <rid> --run      # 写图片 + 写库
  python fig_from_doc.py <rid> --max 8    # 只处理前 8 道（试批）

原理：
  1) 卷子若是 .doc/.docx，先用 Word/WPS COM 导出 PDF（缓存到 data/tmp_wmf/conv/）
  2) PDF 里按题干前若干字定位每题的纵坐标区间
  3) 区间内的矢量图(get_drawings)、嵌入图(get_image_rects) 合并成一个包围盒
  4) 200dpi 裁图 → data/media/<rid>/fig_<rid>_q<seq>.png，写 images + 题干尾 【IMG:】
"""
import os, re, sys, json, sqlite3, time
import pymupdf
from normalize import match_key as norm

APP = os.path.dirname(os.path.abspath(__file__))
DB = os.path.join(APP, 'data', 'app.db')
MEDIA = os.path.join(APP, 'data', 'media')
CONV = os.path.join(APP, 'data', 'tmp_wmf', 'conv')
PUNCT = re.compile(
    r'[\s\u3000，。、；：？！“”‘’（）()《》【】\[\]…—·,.;:?!"\'`~/\\+=*^%$#@<>'
    r'＝＋－×÷∠△⊥∥°①②③④⑤⑥⑦⑧⑨⑩-]')


CJK = re.compile(r'[\u4e00-\u9fff]{8,}')


def anchors_of(stem):
    """从题干里取若干个中文片段当锚点（避开公式、图片标记）"""
    s = re.sub(r'【IMG:[^】]*】', '', stem or '')
    out = []
    for run in CJK.findall(s):
        out.append(run[:12])
    # 补：跨标点的中文串（去掉标点后再切）
    flat = norm(s)
    out += [flat[i:i + 12] for i in range(0, max(1, len(flat) - 8), 6)]
    seen, res = set(), []
    for a in out:
        a = a[:10]
        if len(a) >= 6 and a not in seen:
            seen.add(a)
            res.append(a)
    if not res:      # 题干汉字太少（公式被吃光），退而求其次用 4 字片段
        for run in re.findall(r'[\u4e00-\u9fff]{4,}', s):
            for k in range(0, max(1, len(run) - 3)):
                a = run[k:k + 6]
                if a not in seen:
                    seen.add(a)
                    res.append(a)
            if len(res) >= 4:
                break
    return res[:6]


_APP = [None]


def to_pdf(path, rid):
    """doc/docx → pdf，返回 pdf 路径"""
    if path.lower().endswith('.pdf'):
        return path
    os.makedirs(CONV, exist_ok=True)
    out = os.path.join(CONV, 'c%d.pdf' % rid)
    if os.path.exists(out) and os.path.getsize(out) > 1024:
        return out
    import win32com.client as win32
    last = None
    for attempt in (0, 1):
        try:
            app = _APP[0]
            if app is None:
                app = win32.DispatchEx('Word.Application')
                app.Visible = False
                app.DisplayAlerts = 0
                _APP[0] = app
            doc = app.Documents.Open(os.path.abspath(path), ReadOnly=True, AddToRecentFiles=False)
            try:
                doc.ExportAsFixedFormat(out, 17, False, 0, 0, 0, 0, 0, True, True, 0, True, True, False)
            finally:
                try:
                    doc.Close(False)
                except Exception:
                    pass
            if os.path.exists(out):
                break
        except Exception as e:
            last = e
            _APP[0] = None
            try:
                app.Quit()
            except Exception:
                pass
            time.sleep(3)
    if not os.path.exists(out):
        raise RuntimeError('转换失败: %s' % last)
    return out


def close_word():
    if _APP[0] is not None:
        try:
            _APP[0].Quit()
        except Exception:
            pass
        _APP[0] = None


def line_index(pdf):
    """[(page, y0, x0, y1, x1, normtext)]"""
    idx = []
    for pno in range(len(pdf)):
        d = pdf[pno].get_text('dict')
        for b in d.get('blocks', []):
            if b.get('type') != 0:
                continue
            for ln in b.get('lines', []):
                txt = ''.join(s.get('text', '') for s in ln.get('spans', []))
                n = norm(txt)
                if not n:
                    continue
                x0, y0, x1, y1 = ln['bbox']
                idx.append((pno, y0, x0, y1, x1, n))
    # 同一行里的横向碎片 y 会差零点几，按 3pt 分桶再按 x 排，才是正常阅读顺序
    idx.sort(key=lambda t: (t[0], round(t[1] / 3.0), t[2]))
    return idx


def locate(idx, anchor, after=-1):
    """在行索引里找 anchor（取前 8 字），返回行序号，找不到 -1"""
    a = anchor[:10]
    if len(a) < 4:
        return -1
    n = len(idx)
    for i in range(after + 1, n):
        seg = idx[i][5]
        if a[:8] in seg:
            return i
        # 题干被公式/换行切碎时，把同一页后面几行拼起来再找
        joined = seg
        for k in range(1, 4):
            if i + k < n and idx[i + k][0] == idx[i][0]:
                joined += idx[i + k][5]
                if a[:8] in joined:
                    return i
            else:
                break
    return -1


def locate_q(idx, stem, after=-1):
    """多锚点定位：任意一个中文片段命中即可"""
    for a in anchors_of(stem):
        i = locate(idx, a, after)
        if i >= 0:
            return i
    return -1


def clusters(rects, gap=6.0):
    """把矩形按邻近关系聚成若干块"""
    groups = []
    for r in rects:
        hit = None
        for g in groups:
            u = g[0]
            if (r.x0 <= u.x1 + gap and r.x1 >= u.x0 - gap and r.y0 <= u.y1 + gap and r.y1 >= u.y0 - gap):
                hit = g
                break
        if hit:
            hit[0] |= r
            hit[1].append(r)
        else:
            groups.append([pymupdf.Rect(r), [r]])
    # 二次合并（连锁）
    merged = True
    while merged:
        merged = False
        for i in range(len(groups)):
            for j in range(i + 1, len(groups)):
                a, b = groups[i][0], groups[j][0]
                if (a.x0 <= b.x1 + gap and a.x1 >= b.x0 - gap and a.y0 <= b.y1 + gap and a.y1 >= b.y0 - gap):
                    groups[i][0] = a | b
                    groups[i][1] += groups[j][1]
                    groups.pop(j)
                    merged = True
                    break
            if merged:
                break
    return [g[0] for g in groups]


def figs_in(pdf, pno, y0, y1, page_w):
    """该纵向区间内的图形：返回 [(bbox, n_cluster)]"""
    page = pdf[pno]
    rects = []
    try:
        for dr in page.get_drawings():
            r = pymupdf.Rect(dr['rect'])
            if r.width < 4 or r.height < 4:
                continue
            if r.width > page_w * 0.92 and r.height < 5:      # 表格/页眉横线
                continue
            if r.height > page.rect.height * 0.9:
                continue
            if r.width > page_w * 0.85 and r.height > page.rect.height * 0.4:   # 整页边框/底纹
                continue
            if r.width * r.height > page_w * page.rect.height * 0.5:
                continue
            rects.append(r)
    except Exception:
        pass
    for img in page.get_images(full=True):
        try:
            for r in page.get_image_rects(img[0]):
                if r.width > 6 and r.height > 6:
                    rects.append(pymupdf.Rect(r))
        except Exception:
            pass
    keep = [r for r in rects if (r.y0 + r.y1) / 2 > y0 - 2 and (r.y0 + r.y1) / 2 < y1 + 2]
    # 去掉页眉页脚装饰、横幅（宽扁）、超大块
    ph, pw = page.rect.height, page.rect.width
    keep = [r for r in keep
            if r.height >= 12 and r.height <= ph * 0.6
            and not (r.width > pw * 0.42 and r.height < 45)
            and not ((r.y0 + r.y1) / 2 < ph * 0.07 or (r.y0 + r.y1) / 2 > ph * 0.94)]
    if not keep:
        return []
    u = keep[0]
    for r in keep[1:]:
        u |= r
    return [(u, 0)] + [(c, 1) for c in clusters(keep)]


def pick(cl, gap=30.0):
    """从多个图形块里挑一组：以面积最大的块为锚，吸附 30pt 以内的兄弟子图"""
    if not cl:
        return None
    big = max(cl, key=lambda r: r.width * r.height)
    u = pymupdf.Rect(big)
    for c in cl:
        if c is big:
            continue
        if (c.x0 <= u.x1 + gap and c.x1 >= u.x0 - gap and c.y0 <= u.y1 + gap and c.y1 >= u.y0 - gap):
            u |= c
    return u


def grid4(cl):
    """四块是否排成 2×2（4 个选项图）"""
    if len(cl) != 4:
        return False
    cl = sorted(cl, key=lambda r: (r.y0, r.x0))
    top, bot = cl[:2], cl[2:]
    if not (top[0].y0 < bot[0].y0 - 10):
        return False
    if not (abs(top[0].y0 - top[1].y0) < 25 and abs(bot[0].y0 - bot[1].y0) < 25):
        return False
    w = [r.width for r in cl]
    if max(w) > 3.0 * min(w):
        return False
    return True


def clean_text_near(pdf2, idx, pno, figrects, margin=6.0):
    """把落在裁图框里、但不属于任何子图的文字涂白（避免答案/邻题文字混进图）"""
    page = pdf2[pno]
    for (p, y0, x0, y1, x1, _t) in idx:
        if p != pno:
            continue
        r = pymupdf.Rect(x0, y0, x1, y1)
        inside = False
        for c in figrects:
            if (r.x0 >= c.x0 - margin and r.x1 <= c.x1 + margin
                    and r.y0 >= c.y0 - margin and r.y1 <= c.y1 + margin):
                inside = True
                break
        if not inside:
            page.draw_rect(r + (-0.5, -0.5, 0.5, 0.5), color=None, fill=(1, 1, 1), overlay=True)


def save_trim(page, clip, path, dpi=200, pad=6):
    """裁图后按墨迹再修一次边，去掉右侧/下方多余空白"""
    page.get_pixmap(dpi=dpi, clip=clip).save(path)
    try:
        from PIL import Image, ImageOps
        with Image.open(path) as im:
            g = im.convert('L')
        bb = ImageOps.invert(g).getbbox()
        if bb:
            box = (max(0, bb[0] - pad), max(0, bb[1] - pad),
                   min(g.size[0], bb[2] + pad), min(g.size[1], bb[3] + pad))
            if (box[2] - box[0]) > 10 and (box[3] - box[1]) > 10:
                g.crop(box).save(path)
    except Exception:
        pass


def figs_tail(pdf, p0, y1, head=150.0):
    """本题区间之外找图：先看本页底部，再看下一页顶部"""
    ph = pdf[p0].rect.height
    pw = pdf[p0].rect.width
    bands = [(p0, y1, ph * 0.945)]
    if p0 + 1 < len(pdf):
        bands.append((p0 + 1, ph * 0.03, head))
    for pno, ya, yb in bands:
        cand = figs_in(pdf, pno, ya, yb, pw)
        if not cand:
            continue
        # 跨页取到的必须像个图：别把页眉小图标、装饰线当图
        cl = [(c, f) for c, f in cand[1:] if c.height >= 30 or c.width >= 80]
        if cl:
            u = cl[0][0]
            for c, _f in cl[1:]:
                u |= c
            return pno, [(u, 0)] + cl
    return p0, []


def run(rid, do_write, maxn=0):
    con = sqlite3.connect(DB)
    con.row_factory = sqlite3.Row
    res = con.execute('select id, path, ext, name from resources where id=?', (rid,)).fetchone()
    if not res:
        print('no resource', rid)
        return
    qs = [dict(x) for x in con.execute("""select id, seq, stem, images, qtype from questions where resource_id=?
        and stem like '%如图%' and coalesce(images,'') in ('','[]') and stem not like '%【IMG:%'
        order by seq""", (rid,)).fetchall()]
    if maxn:
        qs = qs[:maxn]
    # 题干几乎没汉字（公式被吃光）→ 没法按文字定位，直接跳过，省掉转 PDF
    naive = [q for q in qs if CJK.search(q['stem'])]
    if not naive:
        print('rid %d 缺图 %d 道，但题干无汉字锚点，跳过' % (rid, len(qs)))
        con.close()
        return 0, 0
    qs = naive
    print('rid %d %s 缺图 %d 道' % (rid, res['ext'], len(qs)))
    if not qs:
        return
    pdf_path = to_pdf(res['path'], rid)
    pdf = pymupdf.open(pdf_path)
    pdf2 = pymupdf.open(pdf_path)
    idx = line_index(pdf)
    print('  PDF %d 页，文本行 %d' % (len(pdf), len(idx)))
    # 所有题（不止缺图的）用来定边界
    all_q = con.execute('select id, seq, stem from questions where resource_id=? order by seq', (rid,)).fetchall()
    anchors = {}
    pos = []
    last = -1
    for q in all_q:
        i = locate_q(idx, q['stem'], last)
        if i < 0:
            i = locate_q(idx, q['stem'], -1)   # 顺序错乱时全篇再找一次
        if i >= 0:
            anchors[q['id']] = i
            pos.append((i, q['id']))
            last = i
    outdir = os.path.join(MEDIA, str(rid))
    os.makedirs(outdir, exist_ok=True)
    ok = skip = 0
    for q in qs:
        i = anchors.get(q['id'])
        if i is None:
            i = locate_q(idx, q['stem'])
        if i is None or i < 0:
            print('  #%d 定位失败：%s' % (q['id'], norm(q['stem'])[:24]))
            skip += 1
            continue
        nxt = [k for k, _ in pos if k > i]
        j = min(nxt) if nxt else None
        p0, y0 = idx[i][0], idx[i][1] - 2
        if j is not None and idx[j][0] == p0:
            p1, y1 = p0, idx[j][1] - 2
        else:
            p1 = p0
            tail = [t[3] for t in idx if t[0] == p0]
            y1 = min((max(tail) + 8) if tail else pdf[p0].rect.height, pdf[p0].rect.height * 0.92)
        cand = figs_in(pdf, p0, y0, y1, pdf[p0].rect.width)
        figp = p0
        if not cand:
            figp, cand = figs_tail(pdf, p0, y1)
            if cand:
                print('  #%d 区间内没图，改取%s p%d 的图' % (q['id'], '本页底部' if figp == p0 else '下一页顶部', figp + 1))
        if not cand:
            print('  #%d 区间内无图形' % q['id'])
            skip += 1
            continue
        cl = [c for c, _ in cand[1:]]
        made = []
        if q['qtype'] == 'choice' and grid4(cl):
            cl = sorted(cl, key=lambda r: (round(r.y0 / 20), r.x0))
            clean_text_near(pdf2, idx, figp, cl)
            for k, c in enumerate(cl):
                cb = (c + (-2, -2, 2, 2)) & pdf2[figp].rect
                nm = 'fig_%d_q%s_%s.png' % (rid, q['seq'], 'ABCD'[k])
                save_trim(pdf2[figp], cb, os.path.join(outdir, nm))
                made.append(nm)
            print('  #%d 四选项图 → %s' % (q['id'], ', '.join('ABCD')))
        else:
            bb = (pick(cl) or cand[0][0]) + (-3, -3, 3, 3)
            bb &= pdf[figp].rect
            if bb.height < 12 or bb.width < 12:
                print('  #%d 图形太小 %.0fx%.0f' % (q['id'], bb.width, bb.height))
                skip += 1
                continue
            nm = 'fig_%d_q%s.png' % (rid, q['seq'])
            clean_text_near(pdf2, idx, figp, [pick(cl) or cand[0][0]])
            save_trim(pdf2[figp], bb, os.path.join(outdir, nm))
            made = [nm]
            print('  #%d p%d y%.0f-%.0f 图 %.0fx%.0fpt → %s' % (q['id'], figp + 1, y0, y1, bb.width, bb.height, nm))
        if do_write:
            imgs = json.loads(q['images'] or '[]')
            for nm in made:
                if nm not in imgs:
                    imgs.append(nm)
                q['stem'] = q['stem'].rstrip() + ' 【IMG:%s】' % nm
            con.execute('update questions set images=?, stem=?, cond_bad=0, cond_reason=NULL where id=?',
                        (json.dumps(imgs, ensure_ascii=False), q['stem'], q['id']))
        ok += 1
    if do_write:
        con.commit()
    con.close()
    pdf.close()
    pdf2.close()
    print('  成功 %d，跳过 %d' % (ok, skip))
    return ok, skip


if __name__ == '__main__':
    rid = int(sys.argv[1])
    run(rid, '--run' in sys.argv, int(sys.argv[sys.argv.index('--max') + 1]) if '--max' in sys.argv else 0)

# -*- coding: utf-8 -*-
"""缺图回补第2条路线：图形就近归题（不依赖题干文字定位）

  python fig_near.py <rid>          # 只看
  python fig_near.py <rid> --run    # 写图 + 写库
  python fig_near.py <rid> --max 8

专治「题干被公式吞掉、按文字定位不到图」的讲义/练习卷：
  1) 在 PDF 里找每一行开头的题号（1. 2． 3、）
  2) 题号顺序与库里的题目顺序对齐（题号间那段就是这道题的地盘）
  3) 地盘里的矢量图/位图聚块，取最大一组裁出来
"""
import os, re, sys, json, sqlite3
import pymupdf
import fig_from_doc as F

APP = os.path.dirname(os.path.abspath(__file__))
DB = os.path.join(APP, 'data', 'app.db')
MEDIA = os.path.join(APP, 'data', 'media')

MARK = re.compile(r'^\s*(\d{1,3})\s*[.．、,，)）]\s*')
HEAD = re.compile(r'^\s*(\d{1,3})\s*[.．、,，)）]')


def rects_of(page, thin=True):
    """页面上的矢量/位图矩形。thin=True 时把零粗细的表格线撑成 1pt，别被尺寸过滤掉"""
    out = []
    try:
        for dr in page.get_drawings():
            r = pymupdf.Rect(dr['rect'])
            if thin:
                if r.width < 1:
                    r.x1 = r.x0 + 1
                if r.height < 1:
                    r.y1 = r.y0 + 1
            out.append(r)
    except Exception:
        pass
    for im in page.get_images(full=True):
        try:
            for r in page.get_image_rects(im[0]):
                if r.width > 12 and r.height > 12:
                    out.append(pymupdf.Rect(r))
        except Exception:
            pass
    return out


def figs_in2(page, y0, y1):
    """区间内的图形块（保留表格细线，能抓日历/统计表这种线框图）"""
    ph, pw = page.rect.height, page.rect.width
    rs = []
    for r in rects_of(page):
        cy = (r.y0 + r.y1) / 2
        if cy < y0 - 2 or cy > y1 + 2:
            continue
        if r.width > pw * 0.95 and r.height < 6:        # 页宽横线
            continue
        if cy < ph * 0.06 or cy > ph * 0.95:            # 页眉头脚
            continue
        if r.width * r.height > pw * ph * 0.6:
            continue
        rs.append(r)
    if not rs:
        return []
    cl = F.clusters(rs, gap=9.0)
    keep = []
    for c in cl:
        if c.width * c.height < 1200:
            continue
        if c.width > pw * 0.42 and c.height < 40:       # 横幅/装饰条
            continue
        if c.height >= 40 or c.width >= 90:
            keep.append(c)
    if not keep:
        return []
    keep.sort(key=lambda r: (r.y0, r.x0))
    return keep


def text_inside(idx, pno, rect, margin=3.0):
    """裁框内落进的文字总字数（用来判断是不是把解答文字也框进来了）"""
    n = 0
    for (p, y0, x0, y1, x1, txt) in idx:
        if p != pno:
            continue
        if (x0 >= rect.x0 - margin and x1 <= rect.x1 + margin
                and y0 >= rect.y0 - margin and y1 <= rect.y1 + margin):
            n += len(re.sub(r'\s', '', txt))
    return n


def row4(cl):
    """四个选项图横排成一行（1×4）"""
    if len(cl) != 4:
        return False
    ys = [round((r.y0 + r.y1) / 2) for r in cl]
    hs = [r.height for r in cl]
    ws = [r.width for r in cl]
    if max(ys) - min(ys) > 22:
        return False
    if min(hs) < 18 or max(hs) > 4 * min(hs):
        return False
    if min(ws) < 18 or max(ws) > 4 * min(ws):
        return False
    return True


def raw_index(pdf):
    """[(page, y0, x0, y1, x1, 原文, 行宽)]"""
    idx = []
    for pno in range(len(pdf)):
        d = pdf[pno].get_text('dict')
        for b in d.get('blocks', []):
            if b.get('type') != 0:
                continue
            for ln in b.get('lines', []):
                txt = ''.join(s.get('text', '') for s in ln.get('spans', [])).strip()
                if not txt:
                    continue
                x0, y0, x1, y1 = ln['bbox']
                idx.append((pno, y0, x0, y1, x1, txt))
    idx.sort(key=lambda t: (t[0], round(t[1] / 3.0), t[2]))
    return idx


def markers(idx, pdf):
    """题号行的位置 [(page, y0, number)]"""
    out = []
    for (p, y0, x0, y1, x1, txt) in idx:
        m = MARK.match(txt)
        if not m:
            continue
        if x0 > pdf[p].rect.width * 0.42:      # 排在右边的不是题号
            continue
        out.append((p, y0, int(m.group(1))))
    return out


def printed_no(stem):
    m = HEAD.match(stem or '')
    return int(m.group(1)) if m else None


def run(rid, do_write, maxn=0, verbose=True):
    con = sqlite3.connect(DB)
    con.row_factory = sqlite3.Row
    res = con.execute('select id, path, ext, name from resources where id=?', (rid,)).fetchone()
    if not res:
        return 0, 0
    goods = [dict(x) for x in con.execute("""select id, seq, stem, images, qtype from questions where resource_id=?
        and stem like '%如图%' and coalesce(images,'') in ('','[]') and stem not like '%【IMG:%'
        order by seq""", (rid,)).fetchall()]
    if not goods:
        con.close()
        return 0, 0
    pdf_path = F.to_pdf(res['path'], rid)
    pdf = pymupdf.open(pdf_path)
    pdf2 = pymupdf.open(pdf_path)
    idx = raw_index(pdf)
    mk = markers(idx, pdf)
    all_q = [dict(x) for x in con.execute(
        'select id, seq, stem from questions where resource_id=? order by seq', (rid,)).fetchall()]
    if verbose:
        print('rid %d %s：题 %d，题号行 %d，缺图 %d' % (rid, res['ext'], len(all_q), len(mk), len(goods)))
    if len(mk) < 2:
        if verbose:
            print('  题号行太少，跳过')
        con.close()
        pdf.close()
        pdf2.close()
        return 0, 0

    # 定位：先按题干文字锚点（准），锚不上且题干带题号时才用题号行兜底
    nidx = F.line_index(pdf)
    anchors = {}
    last = -1
    for q in all_q:
        i = F.locate_q(nidx, q['stem'], last)
        if i < 0:
            i = F.locate_q(nidx, q['stem'], -1)
        if i >= 0:
            anchors[q['id']] = (nidx[i][0], nidx[i][1])
            last = i
    known = len(anchors)
    drift = abs(len(mk) - len(all_q)) <= max(4, len(all_q) * 0.08)
    for q in all_q:                       # 文字锚不上的，按题号行补
        if q['id'] in anchors:
            continue
        want = printed_no(q['stem'])
        if want is None:
            continue
        cands = [m for m in mk if m[2] == want]
        if len(cands) == 1:
            anchors[q['id']] = (cands[0][0], cands[0][1])
        elif cands and not drift:
            anchors[q['id']] = (cands[0][0], cands[0][1])
    if verbose:
        print('  文字锚点 %d/%d，补后 %d' % (known, len(all_q), len(anchors)))
    if not anchors:
        con.close()
        pdf.close()
        pdf2.close()
        return 0, 0
    order = sorted(anchors.items(), key=lambda kv: kv[1])

    outdir = os.path.join(MEDIA, str(rid))
    os.makedirs(outdir, exist_ok=True)
    pos_of = {qid: p for qid, p in anchors.items()}
    nums = [qid for qid, _ in order]
    used = set()
    ok = skip = 0
    for q in goods[:maxn] if maxn else goods:
        p0, y0 = pos_of.get(q['id'], (None, None))
        if p0 is None:
            if verbose:
                print('  #%d 定位失败' % q['id'])
            skip += 1
            continue
        k = nums.index(q['id'])
        p1, y1 = (pos_of[nums[k + 1]] if k + 1 < len(nums) else (p0, pdf[p0].rect.height * 0.95))
        num = printed_no(q['stem'])
        yend = y1 if p1 == p0 else pdf[p0].rect.height * 0.95
        figp = p0
        cl = []
        try:
            cl = figs_in2(pdf[p0], y0 - 2, yend)
        except Exception:
            cl = []
        if not cl and p0 + 1 < len(pdf):          # 图落到了下一页顶部
            try:
                cl = [c for c in figs_in2(pdf[p0 + 1], pdf[p0 + 1].rect.height * 0.03, 170)
                      if c.height >= 35 or c.width >= 90]
                figp = p0 + 1
            except Exception:
                cl = []
        if not cl and y0 > 120:                   # 图排在题干上面（图在上、字在下）
            try:
                cl = [c for c in figs_in2(pdf[p0], max(30, y0 - 200), y0 - 4)
                      if c.height >= 35 or c.width >= 90]
            except Exception:
                cl = []
        if not cl:
            if verbose:
                print('  #%d %s 区间无图形' % (q['id'], ('第%d题' % num) if num else 'seq%d' % q['seq']))
            skip += 1
            continue
        if q['qtype'] == 'choice' and row4(cl):
            cl = sorted(cl, key=lambda r: r.x0)
            F.clean_text_near(pdf2, idx, figp, cl)
            made = []
            for k, c in enumerate(cl):
                cb = (c + (-2, -2, 2, 2)) & pdf2[figp].rect
                nm = 'fig_%d_q%s_%s.png' % (rid, q['seq'], 'ABCD'[k])
                F.save_trim(pdf2[figp], cb, os.path.join(outdir, nm))
                made.append(nm)
            bb = cl[0]
        elif q['qtype'] == 'choice' and F.grid4(cl):
            cl = sorted(cl, key=lambda r: (round(r.y0 / 20), r.x0))
            F.clean_text_near(pdf2, idx, figp, cl)
            made = []
            for k, c in enumerate(cl):
                cb = (c + (-2, -2, 2, 2)) & pdf2[figp].rect
                nm = 'fig_%d_q%s_%s.png' % (rid, q['seq'], 'ABCD'[k])
                F.save_trim(pdf2[figp], cb, os.path.join(outdir, nm))
                made.append(nm)
            bb = cl[0]
        else:
            bb = (F.pick(cl) or cl[0]) + (-3, -3, 3, 3)
            bb &= pdf[figp].rect
            if bb.height < 12 or bb.width < 12:
                skip += 1
                continue
            if bb.height < 45 and bb.width > 3.2 * bb.height:   # 横切一条：多半切在图上，宁可不补
                if verbose:
                    print('  #%d 裁框太扁 %.0fx%.0f，跳过' % (q['id'], bb.width, bb.height))
                skip += 1
                continue
            if bb.width > 430 or bb.height > 330:               # 太大：多半个版面，八成混了别的东西
                if verbose:
                    print('  #%d 裁框过大 %.0fx%.0f，跳过' % (q['id'], bb.width, bb.height))
                skip += 1
                continue
            if text_inside(idx, figp, bb) > 14:                 # 框里文字太多：混进题干/解答了
                if verbose:
                    print('  #%d 框内文字 %d 字，跳过' % (q['id'], text_inside(idx, figp, bb)))
                skip += 1
                continue
            nm = 'fig_%d_q%s.png' % (rid, q['seq'])
            F.clean_text_near(pdf2, idx, figp, [F.pick(cl) or cl[0]])
            F.save_trim(pdf2[figp], bb, os.path.join(outdir, nm))
            made = [nm]
        if verbose:
            print('  #%d %s p%d %.0fx%.0fpt → %s' % (q['id'], ('第%d题' % num) if num else 'seq%d' % q['seq'], figp + 1, bb.width, bb.height, ','.join(made)))
        key = (figp, round(bb.x0), round(bb.y0), round(bb.x1), round(bb.y1))
        if key in used:
            if verbose:
                print('  #%d 与上一题同框，跳过（免得一图两贴）' % q['id'])
            skip += 1
            continue
        used.add(key)
        if do_write:
            imgs = json.loads(q['images'] or '[]')
            stem = q['stem']
            for nm in made:
                if nm not in imgs:
                    imgs.append(nm)
                stem = stem.rstrip() + ' 【IMG:%s】' % nm
            con.execute('update questions set images=?, stem=?, cond_bad=0, cond_reason=NULL where id=?',
                        (json.dumps(imgs, ensure_ascii=False), stem, q['id']))
        ok += 1
    if do_write:
        con.commit()
    con.close()
    pdf.close()
    pdf2.close()
    if verbose:
        print('  成功 %d，跳过 %d' % (ok, skip))
    return ok, skip


if __name__ == '__main__':
    rid = int(sys.argv[1])
    run(rid, '--run' in sys.argv, int(sys.argv[sys.argv.index('--max') + 1]) if '--max' in sys.argv else 0)

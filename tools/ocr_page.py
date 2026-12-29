# -*- coding: utf-8 -*-
r"""整页 OCR（扫描件用）：渲染页 → rapidocr → 按坐标还原行与列（含双栏检测）

只用于「无文本层」的扫描件，输出带坐标的行，供切题使用。
不写回 stem/answer（错字风险），只产 OCR 候选文本 + 置信度，供人工抽检。

D256：扫描件里相当一部分是双栏排版（2023 年 35 校联考、南山南实卷），
按 y 单维聚类会把左右两栏的句子拼成一行，题号被埋在行中间 → 切题直接崩。
所以先做竖直投影找栏间空白（gutter），再在每列内部聚类。
"""
import os
import sys
import pymupdf

sys.path.insert(0, r'E:\jin\netclass')
import imgocr


def render_page(p, pageno, zoom=1.8):
    doc = pymupdf.open(p)
    pg = doc[pageno]
    pix = pg.get_pixmap(matrix=pymupdf.Matrix(zoom, zoom))
    out = os.path.join(r'E:\jin\netclass\data\export\_ocr_page',
                       'p%d_%d_z%.1f.png' % (abs(hash(p)) % 10 ** 8, pageno, zoom))
    os.makedirs(os.path.dirname(out), exist_ok=True)
    pix.save(out)
    doc.close()
    return out


def raw_items(png):
    """OCR 原始框：[{x0,x1,y,h,text,conf}]"""
    res, _ = imgocr.engine()(png)
    items = []
    for box, txt, conf in (res or []):
        if not txt:
            continue
        xs = [pt[0] for pt in box]
        ys = [pt[1] for pt in box]
        items.append(dict(x0=min(xs), x1=max(xs), y=(min(ys) + max(ys)) / 2.0,
                          h=max(ys) - min(ys), text=txt.strip(), conf=float(conf)))
    return items


def find_gutter(items, min_gap_ratio=0.014, zone=(0.28, 0.72)):
    """找栏间分界线：双栏排版里右栏每行的 x0 会集结在同一个 x 上。
    先用「行首 x0 的众数」定位右栏左界（比投影更稳：页眉横跨会污染投影）。"""
    if len(items) < 12:
        return None
    x_min = min(d['x0'] for d in items)
    x_max = max(d['x1'] for d in items)
    w = x_max - x_min
    if w <= 0:
        return None
    step = 10.0
    buckets = {}
    for d in items:
        b = int((d['x0'] - x_min) / step)
        buckets.setdefault(b, []).append(d)
    best = None
    for b, ds in buckets.items():
        x = x_min + b * step
        if not (zone[0] * w < x - x_min < zone[1] * w):
            continue
        if len(ds) < max(4, 0.12 * len(items)):
            continue
        right = [d for d in items if d['x0'] >= x - 2]
        if len(right) < 0.18 * len(items):
            continue
        # 右栏行不应横跨到左栏：右半部分框的 x1 中位数要明显大于 x
        med_x1 = sorted(d['x1'] for d in right)[len(right) // 2]
        if med_x1 - x < 0.08 * w:
            continue
        if best is None or len(right) > best[1]:
            best = (x, len(right))
    if best is None:
        return None
    return best[0]


def cluster_rows(items, row_tol=None):
    if not items:
        return []
    items = sorted(items, key=lambda d: d['y'])
    hs = sorted(d['h'] for d in items)
    tol = row_tol or max(9.0, hs[len(hs) // 2] * 0.55)
    rows, cur, cy = [], [], None
    for it in items:
        if cy is None or abs(it['y'] - cy) <= tol:
            cur.append(it)
            cy = it['y'] if cy is None else (cy + it['y']) / 2.0
        else:
            rows.append(cur)
            cur, cy = [it], it['y']
    if cur:
        rows.append(cur)
    out = []
    for r in rows:
        r.sort(key=lambda d: d['x0'])
        out.append(dict(y=min(d['y'] for d in r), x0=min(d['x0'] for d in r),
                        x1=max(d['x1'] for d in r),
                        text=''.join(d['text'] for d in r),
                        conf=round(sum(d['conf'] for d in r) / len(r), 3),
                        h=max(d['h'] for d in r),
                        col=0))
    return out


def lines_from_items(items, row_tol=None, split_cols=True):
    """从已有原始框重算行（双栏拆分），不重新 OCR"""
    gutter = find_gutter(items) if split_cols else None
    if gutter:
        left = [d for d in items if (d['x0'] + d['x1']) / 2 < gutter + 6]
        right = [d for d in items if (d['x0'] + d['x1']) / 2 >= gutter + 6]
        ls = cluster_rows(left)
        rs = cluster_rows(right)
        for l in rs:
            l['col'] = 1
        lines = ls + rs
    else:
        lines = cluster_rows(items)
    return lines, gutter


def page_lines(png, row_tol=None, split_cols=True):
    """返回 (lines, items, gutter)；lines 按 (col, y) 排序"""
    items = raw_items(png)
    lines, gutter = lines_from_items(items, row_tol, split_cols)
    return lines, items, gutter


def page_text(p, pageno, zoom=1.8):
    png = render_page(p, pageno, zoom)
    lines, items, gutter = page_lines(png)
    return png, lines, gutter


if __name__ == '__main__':
    p = sys.argv[1]
    pg = int(sys.argv[2]) if len(sys.argv) > 2 else 0
    png, lines, gutter = page_text(p, pg)
    print('PNG', png, '行', len(lines), 'gutter', gutter)
    for l in lines:
        print('c%d %5.0f [%4.0f-%4.0f] %.2f %s' % (l['col'], l['y'], l['x0'], l['x1'], l['conf'], l['text']))

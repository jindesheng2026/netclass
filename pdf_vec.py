# -*- coding: utf-8 -*-
"""PDF 矢量公式补图：有些试卷 PDF 的公式不是文字而是矢量路径，
直接抽文本会整段丢失。这里把矢量块按字符位置裁成小图，插回文字行，
得到 "一元二次方程 【IMG:v1_001.png】 的解是" 这样的行。
"""

import os
import re

import pymupdf

WATER = re.compile(r'更多资料扫码关注|更多资料扫码|扫码关注')


def clean(s):
    """去掉 PDF 字体映射失败产生的孤立代理字符，否则写库会报 UnicodeEncodeError"""
    if not s:
        return ''
    return s.encode('utf-8', 'ignore').decode('utf-8')


def _chars(pg):
    out = []
    for b in pg.get_text('rawdict')['blocks']:
        if b['type'] != 0:
            continue
        for l in b['lines']:
            for s in l['spans']:
                for c in s['chars']:
                    ch = c['c']
                    if not ch.strip():
                        continue
                    x0, y0, x1, y1 = c['bbox']
                    out.append((x0, y0, x1, y1, ch))
    return out


def _shapes(pg, min_area=3.0, max_h=48, max_w=300):
    out = []
    for d in pg.get_drawings():
        r = d['rect']
        if r.width * r.height < min_area or r.width > max_w or r.height > max_h:
            continue
        out.append([r.x0, r.y0, r.x1, r.y1])
    return out


def _merge(boxes, gap=6.0):
    boxes = sorted(boxes, key=lambda b: b[0])
    out = []
    for b in boxes:
        if out and b[0] - out[-1][2] <= gap:
            out[-1][2] = max(out[-1][2], b[2])
            out[-1][1] = min(out[-1][1], b[1])
            out[-1][3] = max(out[-1][3], b[3])
        else:
            out.append(list(b))
    return out


def page_rows(pg):
    """返回 [(items, (y0, y1))]，items = [('t', x, 字), ('g', x, (x0,y0,x1,y1))]"""
    chars = _chars(pg)
    shapes = _shapes(pg)
    # 按 y 聚行
    rows = []
    for c in sorted(chars, key=lambda z: (z[1], z[0])):
        for row in rows:
            if abs(row['y0'] - c[1]) <= 4.0:
                row['items'].append(c)
                row['y0'] = min(row['y0'], c[1])
                row['y1'] = max(row['y1'], c[3])
                break
        else:
            rows.append({'y0': c[1], 'y1': c[3], 'items': [c]})
    rows.sort(key=lambda r: r['y0'])

    result = []
    for row in rows:
        h = max(4.0, row['y1'] - row['y0'])
        band = [s for s in shapes
                if row['y0'] - h * 0.5 <= (s[1] + s[3]) / 2 <= row['y1'] + h * 0.5]
        clusters = _merge(band)
        items = []
        ci = 0
        for c in sorted(row['items'], key=lambda z: z[0]):
            while ci < len(clusters) and clusters[ci][0] <= c[0] + 0.5:
                items.append(('g', clusters[ci][0], clusters[ci]))
                ci += 1
            items.append(('t', c[0], c[4]))
        while ci < len(clusters):
            items.append(('g', clusters[ci][0], clusters[ci]))
            ci += 1
        result.append((items, (row['y0'], row['y1'])))
    return result


def row_text(items):
    s = ''
    for kind, x, obj in items:
        s += obj if kind == 't' else '\ue000'
    return s


def render_row(pg, items, prefix, media_dir, state, dpi=300, pad=2.0):
    """把一行里的矢量块裁图，返回带 【IMG:】 的文本"""
    buf = []
    for kind, x, obj in items:
        if kind == 't':
            buf.append(obj)
            continue
        x0, y0, x1, y1 = obj
        clip = pymupdf.Rect(x0 - pad, y0 - pad * 0.8, x1 + pad, y1 + pad * 0.8)
        state[0] += 1
        fn = '%s_%03d.png' % (prefix, state[0])
        pg.get_pixmap(clip=clip, dpi=dpi).save(os.path.join(media_dir, fn))
        buf.append(' 【IMG:%s】 ' % fn)
    return clean(''.join(buf))


def lines_of_page(pg, prefix, media_dir, state, dpi=300, min_shapes=3):
    """整页文字行；矢量块太少就按普通文本返回"""
    rows = page_rows(pg)
    out = []
    for items, bbox in rows:
        text = render_row(pg, items, prefix, media_dir, state, dpi=dpi)
        text = WATER.sub('', text).strip()
        if text:
            out.append(text)
    return out

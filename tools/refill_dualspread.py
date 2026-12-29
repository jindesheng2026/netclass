# -*- coding: utf-8 -*-
"""A3 拼两页的卷：按左右栏重抽图文，补回右半页丢掉的图。

现象：MediaBox 1190 宽（A3 两页并排）、CropBox 只有 595（左半页）。文字靠 pdfplumber
能读全，但图是以 CropBox 渲染的，右半页的图全落在裁剪区外——轻则 0 字节破图，
重则压根没抽出来，于是后半卷的题「有文字没图」。

做法：把一页当两页用。set_cropbox(mediabox) 后按 x 中线切左右栏，每栏各自按 y 排序，
线上文与图混排成 lines，最后交给 parser.parse_lines 切题。

与库里的题按「题干前 16 字」指纹配对，**只在去掉【IMG:】标记后文字完全一致时才认**，
认上了就整条替换 stem/options/images（文字没变，只是图标记回到正确位置）。
文字不一致的题一律不动，进人工队列。

用法：
    python tools/refill_dualspread.py dry 13144          # 对照预览，不写盘不写库
    python tools/refill_dualspread.py run 13144          # 抽图 + 写库（自动备份）
    python tools/refill_dualspread.py run 13144 13219 …  # 多卷
产出：data/双页补图_对照_<rid>.csv、data/_dualspread_bak.json
"""
import csv
import json
import os
import re
import shutil
import sqlite3
import sys

import pymupdf

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
os.chdir(ROOT)
import parser  # noqa: E402

MEDIA = 'data/media'
IMG_RE = re.compile(r'【IMG:[^】]*】')
FOOT_RE = re.compile(r'第\s*(\d+)\s*页')
DPI = 170


def clean(s):
    return re.sub(r'\s+', '', IMG_RE.sub('', s or ''))


def page_items(doc, pno):
    """一页拆成左右两栏，返回 [(栏号, [(y, x, 't'|'i', 内容)], 该栏页脚页码)]"""
    pg = doc[pno]
    orig = pg.cropbox
    try:
        pg.set_cropbox(pg.mediabox)
    except Exception:
        return [], orig
    mb = pg.mediabox
    mid = (mb.x0 + mb.x1) / 2.0
    cols = {0: [], 1: []}
    foot = {0: None, 1: None}
    d = pg.get_text('dict')
    for b in d.get('blocks', []):
        if b.get('type') != 0:
            continue
        for l in b.get('lines', []):
            txt = ''.join(s['text'] for s in l.get('spans', [])).strip()
            if not txt:
                continue
            x0, y0, x1, y1 = l['bbox']
            c = 0 if (x0 + x1) / 2 < mid else 1
            cols[c].append((y0, x0, 't', txt, None))
            m = FOOT_RE.search(txt)
            if m and y0 > mb.height * 0.9:
                foot[c] = int(m.group(1))
    for img in pg.get_images(full=True):
        for rect in pg.get_image_rects(img[0]):
            if rect.width < 24 or rect.height < 24:
                continue
            # 站点水印：约 34pt 近方形小图
            if rect.width <= 42 and rect.height <= 42 and 0.85 <= rect.width / max(rect.height, 1) <= 1.18:
                continue
            c = 0 if (rect.x0 + rect.x1) / 2 < mid else 1
            cols[c].append((rect.y0, rect.x0, 'i', rect, img[0]))
    out = [(0, sorted(cols[0], key=lambda z: (round(z[0], 1), z[1])), foot[0]),
           (1, sorted(cols[1], key=lambda z: (round(z[0], 1), z[1])), foot[1])]
    return out, orig


def build_lines(doc, media_dir, prefix):
    """整卷 → lines（两栏各自成页，同一页码只取第一次出现）+ 图数"""
    os.makedirs(media_dir, exist_ok=True)
    nimg = 0
    lines = []
    seen_pages = set()
    for pno in range(doc.page_count):
        cols, orig = page_items(doc, pno)
        pg = doc[pno]
        for _c, items, fpage in cols:
            if not items:
                continue
            if fpage is not None:
                if fpage in seen_pages:
                    continue          # 这份卷每张 A3 都印了两遍，同页码第二次直接丢
                seen_pages.add(fpage)
            for _y, _x, kind, val, xref in items:
                if kind == 't':
                    lines.append(val)
                    continue
                nimg += 1
                fn = '%s_%d.png' % (prefix, nimg)
                fp = os.path.join(media_dir, fn)
                if not os.path.exists(fp):
                    try:
                        pix = pg.get_pixmap(clip=pymupdf.Rect(val), dpi=DPI)
                        pix.save(fp)
                        if os.path.getsize(fp) == 0:
                            os.remove(fp)
                            nimg -= 1
                            continue
                    except Exception:
                        nimg -= 1
                        continue
                lines.append(' 【IMG:%s】 ' % fn)
            lines.append('')
        try:
            pg.set_cropbox(orig)
        except Exception:
            pass
    return lines, nimg


def main():
    mode = sys.argv[1] if len(sys.argv) > 1 else 'dry'
    rids = [int(x) for x in sys.argv[2:] if x.isdigit()]
    if not rids:
        print('用法：refill_dualspread.py dry|run 卷ID [卷ID…]')
        return
    conn = sqlite3.connect('data/app.db')
    bak = {}
    if os.path.exists('data/_dualspread_bak.json'):
        bak = json.load(open('data/_dualspread_bak.json', encoding='utf-8'))
    tpl = 'data/_ds_tmp/%d'
    total_ok = total_skip = 0
    for rid in rids:
        row = conn.execute('select path, name, subject from resources where id=?', (rid,)).fetchone()
        if not row or not os.path.exists(row[0]):
            print('卷%d 源文件不在，跳过' % rid)
            continue
        subject = row[2] or '数学'
        doc = pymupdf.open(row[0])
        tmp = tpl % rid
        lines, nimg = build_lines(doc, tmp, 'm%d' % rid)
        doc.close()
        qs = parser.parse_lines(lines, unit_hint='', subject=subject)
        for i, q in enumerate(qs, 1):
            q['seq'] = i
        if mode == 'run':
            # 新图落到正式 media 目录，题面里的标记才找得到
            dst = os.path.join(MEDIA, str(rid))
            os.makedirs(dst, exist_ok=True)
            moved = 0
            for fn in os.listdir(tmp):
                if fn.startswith('m%d_' % rid) and fn.endswith('.png'):
                    shutil.copy2(os.path.join(tmp, fn), os.path.join(dst, fn))
                    moved += 1
            print('  新图入库 %d 张 → data/media/%d/' % (moved, rid), flush=True)
        old = conn.execute('select id, seq, stem, options, images from questions '
                           'where resource_id=? order by seq', (rid,)).fetchall()
        by_clean = {}
        for qid, seq, stem, opt, imgs in old:
            by_clean.setdefault(clean(stem)[:16], []).append((qid, seq, stem, opt, imgs))
        rows, nok = [], 0
        for q in qs:
            key = clean(q['stem'])[:16]
            cand = by_clean.get(key) or []
            if not cand:
                rows.append([q['seq'], key, '库里没有同题', len(IMG_RE.findall(q['stem'])), 0])
                continue
            qid, seq, stem, opt, imgs = cand.pop(0)
            same = clean(stem) == clean(q['stem'])
            rows.append([seq, key, '文字一致' if same else '文字不同', len(IMG_RE.findall(q['stem'])),
                         len(IMG_RE.findall(stem))])
            if not same:
                continue
            nok += 1
            if mode == 'run':
                bak[str(qid)] = {'stem': stem, 'options': opt, 'images': imgs}
                optv = q.get('options')
                if isinstance(optv, (list, tuple)):
                    optv = json.dumps(list(optv), ensure_ascii=False)
                imgv = q.get('images')
                if isinstance(imgv, (list, tuple)):
                    imgv = json.dumps(list(imgv), ensure_ascii=False)
                conn.execute('update questions set stem=?, options=?, images=? where id=?',
                             (q['stem'], optv or '', imgv or '', qid))
        conn.commit()
        with open('data/双页补图_对照_%d.csv' % rid, 'w', encoding='utf-8-sig', newline='') as f:
            w = csv.writer(f)
            w.writerow(['题号', '题干前16字', '判定', '新图数', '旧图数'])
            w.writerows(rows)
        print('卷%d｜新切 %d 题 / 抽图 %d 张｜可替换 %d 题｜对照表 data/双页补图_对照_%d.csv'
              % (rid, len(qs), nimg, nok, rid), flush=True)
        total_ok += nok
        total_skip += len(qs) - nok
    if mode == 'run':
        json.dump(bak, open('data/_dualspread_bak.json', 'w', encoding='utf-8'), ensure_ascii=False)
    print('%s 结束：可替换 %d 题，跳过 %d 题' % (mode, total_ok, total_skip))


if __name__ == '__main__':
    main()

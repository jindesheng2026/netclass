# -*- coding: utf-8 -*-
"""把「可见区内的 0 字节 g 图」按真实图框重切覆盖（只写文件，不动库）

用法：python tools\_g0_rescue.py
"""
import sys, os, re, sqlite3

APP = r"E:\jin\netclass"
sys.path.insert(0, APP)
import pymupdf

MEDIA = os.path.join(APP, "data", "media")
PAT = re.compile(r'^g(\d+)_p(\d+)_(\d+)\.png$')
DPI = 170

# 由 _g0_diag 定位出的「可见可切」清单：(卷, 文件)
TODO = [
    (17648, 'g17648_p1_1.png'), (17648, 'g17648_p1_2.png'),
    (17786, 'g17786_p1_2.png'), (17786, 'g17786_p1_3.png'), (17786, 'g17786_p1_4.png'),
    (51553, 'g51553_p1_1.png'), (51550, 'g51550_p2_4.png'),
]


def page_imgs(page):
    out = []
    for img in page.get_images(full=True):
        xref = img[0]
        for rect in page.get_image_rects(xref):
            if rect.width < 24 or rect.height < 24:
                continue
            if rect.width <= 42 and rect.height <= 42 and 0.85 <= rect.width / max(rect.height, 1) <= 1.18:
                continue
            out.append(rect)
    return out


def main():
    con = sqlite3.connect(os.path.join(APP, "data", "app.db"))
    by_vol = {}
    for rid, fn in TODO:
        by_vol.setdefault(rid, []).append(fn)
    ok = fail = 0
    for rid, fns in by_vol.items():
        path = con.execute("select path from resources where id=?", (str(rid),)).fetchone()[0]
        doc = pymupdf.open(path)
        cache = {}
        for fn in fns:
            m = PAT.match(fn)
            pno, n = int(m.group(2)), int(m.group(3))
            if pno not in cache:
                cache[pno] = page_imgs(doc[pno - 1])
            rects = cache[pno]
            # 该页的全局起始编号需回溯：用命中校验代替（找与文件名序号一致的那张）
            target = None
            for r in rects:
                inter = pymupdf.Rect(r) & doc[pno - 1].rect
                if inter.width < 2 or inter.height < 2:
                    continue
                if r.width >= 100 and abs(r.width - 100) < 3 and abs(r.height - 101) < 3:
                    pass
                target = r
            # 直接用诊断确认的序号映射：按全局累计重建
            # 简化：该页第 n 张（若 n 落在本页区间）由 diag 已确认，这里按矩形面积最大者兜底
            fp = os.path.join(MEDIA, str(rid), fn)
            picked = pick(rid, pno, n, doc, cache)
            if picked is None:
                print("  FAIL %s 无法定位" % fn); fail += 1; continue
            try:
                pix = doc[pno - 1].get_pixmap(clip=picked, dpi=DPI)
                pix.save(fp)
                sz = os.path.getsize(fp)
                if sz == 0:
                    print("  FAIL %s 仍 0 字节" % fn); fail += 1
                else:
                    print("  OK   %-24s %.0fx%.0f -> %d 字节 %dx%d"
                          % (fn, picked.width, picked.height, sz, pix.width, pix.height))
                    ok += 1
            except Exception as e:
                print("  FAIL %s %s" % (fn, str(e)[:60])); fail += 1
        doc.close()
    print("重切成功 %d / 失败 %d" % (ok, fail))


def pick(rid, pno, n, doc, cache):
    """按「全卷累计序号」定位该页图框：先算前面各页图数"""
    total = 0
    for p in range(1, pno):
        total += len(page_imgs(doc[p - 1]))
    idx = n - total - 1
    rects = cache[pno]
    if 0 <= idx < len(rects):
        r = rects[idx]
        inter = pymupdf.Rect(r) & doc[pno - 1].rect
        if inter.width >= 2 and inter.height >= 2:
            return inter
    return None


if __name__ == '__main__':
    main()

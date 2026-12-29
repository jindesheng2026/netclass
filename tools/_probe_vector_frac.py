# -*- coding: utf-8 -*-
"""探针：53644 的 PDF 里，分式/根号到底是矢量路径还是小图？
检验「按坐标重建公式」这条路是否可行。
"""
import pymupdf, sqlite3, collections

con = sqlite3.connect(r'E:\jin\netclass\data\app.db')
p = con.execute('SELECT path FROM resources WHERE id=53644').fetchone()[0]
doc = pymupdf.open(p)

for pno in (1, 2, 90):
    if pno >= len(doc):
        continue
    pg = doc[pno]
    dic = pg.get_text('dict')
    spans = []
    for b in dic['blocks']:
        if b['type'] != 0:
            continue
        for l in b['lines']:
            for s in l['spans']:
                if s['text'].strip():
                    spans.append(s)
    dr = pg.get_drawings()
    hz = [d for d in dr if d['rect'].height < 1.6 and d['rect'].width > 6]
    si = [d for d in dr if d['rect'].height > 4 and d['rect'].width < 6]
    imgs = pg.get_images(full=True)
    print('--- p%d  文字 span %d 个 | 图形 %d 条（水平线 %d，竖斜线 %d）| 图片 %d 张'
          % (pno, len(spans), len(dr), len(hz), len(si), len(imgs)))
    print('    前 6 个 span:')
    for s in spans[:6]:
        print('      bbox=(%.0f,%.0f,%.0f,%.0f) size=%.1f %r'
              % (s['bbox'][0], s['bbox'][1], s['bbox'][2], s['bbox'][3], s['size'], s['text'][:26]))
    print('    前 4 条水平线:')
    for d in hz[:4]:
        r = d['rect']
        print('      y=%.1f x=%.0f..%.0f w=%.1f h=%.1f' % (r.y0, r.x0, r.x1, r.width, r.height))
    # 找「一根横线，上下各有一组数字」的分式结构
    hits = 0
    for d in hz:
        r = d['rect']
        up = [s for s in spans if s['bbox'][3] <= r.y0 + 0.5 and s['bbox'][1] >= r.y0 - 12
              and s['bbox'][0] >= r.x0 - 2 and s['bbox'][2] <= r.x1 + 2]
        dn = [s for s in spans if s['bbox'][1] >= r.y1 - 0.5 and s['bbox'][3] <= r.y1 + 12
              and s['bbox'][0] >= r.x0 - 2 and s['bbox'][2] <= r.x1 + 2]
        if up and dn:
            hits += 1
            if hits <= 3:
                print('    ★ 疑似分式：线 y=%.1f，上=%r 下=%r'
                      % (r.y0, ''.join(s['text'] for s in up)[:14], ''.join(s['text'] for s in dn)[:14]))
    print('    该页可重组的分式结构：%d 处' % hits)
doc.close()

# -*- coding: utf-8 -*-
"""R06 题干图含答案（红字答案图）扫描器
判据来自 D240：红像素比>=0.004 且 黑像素比>=0.0015 且 红切分线位置在 0.35~0.92
用法: python _r06_scan.py [--limit N] [--run]
"""
import sqlite3, re, os, sys, csv, time, random
import numpy as np, cv2

DB = r"E:\jin\netclass\data\app.db"
MEDIA = r"E:\jin\netclass\data\media"
IMG = re.compile(r"【IMG:([^】]+)】")
LIMIT = 0
for i, a in enumerate(sys.argv):
    if a == '--limit':
        LIMIT = int(sys.argv[i + 1])

OCR_ON = '--no-ocr' not in sys.argv
KW = ('解析', '答案', '故选', '解：', '答：', '正确答案', '分析', '详解', '【解】', '【答】')
_ocr = None


def ocr_text(fp):
    global _ocr
    if _ocr is None:
        from rapidocr_onnxruntime import RapidOCR
        _ocr = RapidOCR()
    try:
        res, _ = _ocr(fp)
    except Exception:
        return ''
    return ''.join(x[1] for x in (res or []))


RED_R = 0.004
BLK_R = 0.0015


def read_img(fp):
    ext = os.path.splitext(fp)[1].lower()
    if ext not in ('.png', '.jpg', '.jpeg', '.bmp'):
        return None
    try:
        buf = np.fromfile(fp, dtype=np.uint8)
        im = cv2.imdecode(buf, cv2.IMREAD_COLOR)
    except Exception:
        return None
    return im


def judge(fp):
    """返回 (红字块数, 红字块面积占比, 最下一块红字的位置)"""
    im = read_img(fp)
    if im is None:
        return None
    H, W = im.shape[:2]
    if H < 300 or W < 500 or W * H > 4.0e7:
        return None
    sc = 700.0 / W
    im = cv2.resize(im, (700, max(1, int(H * sc))))
    b, g, r = im[:, :, 0].astype(np.int16), im[:, :, 1].astype(np.int16), im[:, :, 2].astype(np.int16)
    # 收紧红色：纯红印刷字，排除橙黄/深红大色块
    red = ((r > 130) & (g < 90) & (b < 90) & (r - g > 55) & (r - b > 55)).astype(np.uint8)
    blk = ((r < 120) & (g < 120) & (b < 120)).astype(np.uint8)
    if red.sum() == 0:
        return (0, 0.0, None, 0, 0.0)
    n, lab, stats, cen = cv2.connectedComponentsWithStats(red, 8)
    tot = red.size
    cnt = 0
    area = 0
    ymax = 0
    h_img = im.shape[0]
    for i in range(1, n):
        x, y, w, h, a = stats[i]
        if h < 6 or h > 42 or w < 3 or w > 60 or a < 12 or a > 900:
            continue
        # 字符状：细长或方，宽高比不要极端（排除长横线）
        if w > h * 3:
            continue
        cnt += 1
        area += a
        ymax = max(ymax, y + h)
    # 黑字（正文密度闸，用来排除彩色照片/风景图误报）
    nb, lb, sb, cb = cv2.connectedComponentsWithStats(blk, 8)
    bcnt = 0
    barea = 0
    for i in range(1, nb):
        x, y, w, h, a = sb[i]
        if h < 6 or h > 42 or w < 3 or w > 60 or a < 12 or a > 900:
            continue
        if w > h * 3:
            continue
        bcnt += 1
        barea += a
    return (cnt, area / tot, ymax / h_img, bcnt, barea / tot)


c = sqlite3.connect(DB)
c.row_factory = sqlite3.Row
rows = c.execute("SELECT id, resource_id, stem, answer, images FROM questions "
                 "WHERE pickable=1 AND stem LIKE '%【IMG:%'").fetchall()
print('池 %d 题' % len(rows))
if LIMIT:
    random.seed(7)
    rows = random.sample(rows, min(LIMIT, len(rows)))
    print('抽样 %d 题' % len(rows))

t0 = time.time()
stat = {'题': 0, '图': 0, '跳尺寸': 0, '命中': 0}
hits = []
for n, r in enumerate(rows):
    fns = IMG.findall(r['stem'] or '')
    if not fns:
        continue
    stat['题'] += 1
    got = False
    for fn in fns[-2:]:
        fp = os.path.join(MEDIA, str(r['resource_id']), fn)
        v = judge(fp)
        stat['图'] += 1
        if v is None:
            stat['跳尺寸'] += 1
            continue
        rr, br, cut, bc, bbr = v
        if rr >= 10 and bc >= 25 and cut and cut >= 0.30:
            if OCR_ON:
                txt = ocr_text(fp)
                if not any(k in txt for k in KW):
                    stat['OCR否'] = stat.get('OCR否', 0) + 1
                    continue
                hit_txt = txt[:60].replace('\n', ' ')
            else:
                hit_txt = ''
            got = True
            hits.append([r['id'], r['resource_id'], fn, rr, bc, round(cut, 3),
                         (r['stem'] or '')[-50:].replace('\n', ' '), hit_txt])
            break
    if got:
        stat['命中'] += 1
    if n and n % 5000 == 0:
        print('  %d/%d  %.0fs  命中%d' % (n, len(rows), time.time() - t0, stat['命中']))

print(stat, '耗时 %.0fs' % (time.time() - t0))
p = r"E:\jin\netclass\data\export\R06_题干图含答案_20261210.csv"
with open(p, 'w', encoding='utf-8-sig', newline='') as f:
    w = csv.writer(f)
    w.writerow(['题id', '卷id', '图', '红字块数', '黑字块数', '最下红字位置', '题干尾', 'OCR片段'])
    w.writerows(hits)
print('名单', len(hits), '->', p)

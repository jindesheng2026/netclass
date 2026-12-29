# -*- coding: utf-8 -*-
"""img_watermark.py —— 题干图里的「机构水印 / 广告条」批量识别（D249 方案 1）

三步走，每步都比上一步贵，所以靠前一步先把量砍掉：
  1. 尺寸前置筛：水印条要么极扁（高 ≤70px），要么极瘦长（宽高比 ≥4）；
  2. 像素前置筛：非白像素只集中在 ≤3 条水平带（纯文字条的特征，图形图不满足）；
  3. 才做 OCR：文本命中「www / http / .com / 题库 / 有限公司 / 公众号 / 学科网 …」判水印。

命中的处置：把该图的【IMG:fn】标记从题干里摘掉（题干文字一字不动），备份原值可回滚。

用法：
  python tools\\img_watermark.py --n 800        抽样看命中
  python tools\\img_watermark.py --all --dry    全库扫描，只出清单
  python tools\\img_watermark.py --all --apply  扫描并摘标记（先备份）
"""
import argparse
import csv
import os
import re
import sqlite3
import sys
import time

sys.path.insert(0, r'E:\jin\netclass')

DB = r'E:\jin\netclass\data\app.db'
MEDIA = r'E:\jin\netclass\data\media'
IMG = re.compile(r'【IMG:([^】]+)】')

WM = re.compile(r'(www|http|\.com|\.cn|\.net|公众号|微信|QQ|淘宝|京东|学科网|菁优|组卷|'
                r'题库|有限公司|版权所有|翻印|侵权|扫码|关注|下载|软件|教育科技|文化传播)')
CJK = re.compile(r'[\u4e00-\u9fa5]')


def bands(png):
    """返回 (w, h, 非白行带数)。纯文字条：非白像素集中在 1–3 条窄水平带。"""
    from PIL import Image
    try:
        im = Image.open(png).convert('L')
    except Exception:
        return None
    w, h = im.size
    px = im.load()
    rows = []
    step = 1 if h <= 200 else 2
    for y in range(0, h, step):
        dark = 0
        for x in range(0, w, max(1, w // 200)):
            if px[x, y] < 200:
                dark += 1
        rows.append(dark)
    thr = max(1, int(w / max(1, w // 200)) * 0.01)
    n = 0
    prev = False
    for d in rows:
        cur = d > thr
        if cur and not prev:
            n += 1
        prev = cur
    return w, h, n


def size_ok(w, h):
    if h <= 0 or w <= 0:
        return False
    if h <= 70:
        return True
    if w / h >= 4.0:
        return True
    return False


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--n', type=int, default=0)
    ap.add_argument('--all', action='store_true')
    ap.add_argument('--apply', action='store_true')
    ap.add_argument('--dry', action='store_true')
    a = ap.parse_args()

    con = sqlite3.connect(DB, timeout=180)
    con.row_factory = sqlite3.Row
    con.execute('PRAGMA busy_timeout=180000')

    sql = """SELECT q.id qid, q.resource_id rid, q.stem, r.name, r.subject
             FROM questions q LEFT JOIN resources r ON r.id=q.resource_id
             WHERE q.stem LIKE ?"""
    if a.n:
        sql += ' ORDER BY RANDOM() LIMIT %d' % a.n
    else:
        sql += ' ORDER BY q.id'
    t0 = time.time()
    cands = []
    n_img = 0
    for r in con.execute(sql, ('%【IMG:%',)):
        fns = IMG.findall(r['stem'] or '')
        for fn in fns:
            n_img += 1
            p = os.path.join(MEDIA, str(r['rid']), fn)
            if not os.path.exists(p):
                continue
            b = bands(p)
            if not b:
                continue
            w, h, nb = b
            if not size_ok(w, h) or nb > 3:
                continue
            cands.append({'qid': r['qid'], 'rid': r['rid'], 'fn': fn, 'w': w, 'h': h,
                          'nb': nb, 'stem': r['stem'], 'name': r['name'],
                          'subject': r['subject']})
    print('扫过图 %d 张，尺寸+像素前置筛留下 %d 张（%.0fs）' % (n_img, len(cands), time.time() - t0))

    import imgocr
    hits = []
    for i, c in enumerate(cands, 1):
        p = os.path.join(MEDIA, str(c['rid']), c['fn'])
        t = imgocr.ocr(p).get('text') or ''
        c['text'] = t
        cjk = len(CJK.findall(t))
        if WM.search(t.replace(' ', '')) or (cjk >= 8 and len(t) < 120):
            hits.append(c)
        if i % 200 == 0:
            print('  OCR %d/%d，命中 %d（%.0fs）' % (i, len(cands), len(hits), time.time() - t0))

    print('\n候选 %d，判水印 %d' % (len(cands), len(hits)))
    for c in hits[:15]:
        print('  #%d %s %dx%d  %r' % (c['qid'], c['fn'], c['w'], c['h'], c['text'][:70]))

    ts = time.strftime('%Y%m%d_%H%M%S')
    out = r'E:\jin\netclass\data\export\题干水印图_%s.csv' % ts
    with open(out, 'w', newline='', encoding='utf-8-sig') as f:
        w = csv.writer(f)
        w.writerow(['题id', '卷id', '图', '宽', '高', '行带', '判定', 'OCR文本', '卷名', '学科'])
        for c in cands:
            w.writerow([c['qid'], c['rid'], c['fn'], c['w'], c['h'], c['nb'],
                        '水印' if c in hits else '未判', c.get('text', '')[:200],
                        c.get('name'), c.get('subject')])
    print('清单:', out)

    if not a.apply:
        return
    # 摘标记：只摘被判水印的那张图的标记，题干其余内容一字不动
    import json
    bak = []
    ts2 = time.strftime('%Y%m%d_%H%M%S')
    byq = {}
    for c in hits:
        byq.setdefault(c['qid'], []).append(c['fn'])
    for qid, fns in byq.items():
        row = con.execute('SELECT stem FROM questions WHERE id=?', (qid,)).fetchone()
        if not row:
            continue
        old = row['stem']
        new = old
        for fn in fns:
            new = new.replace(' 【IMG:%s】' % fn, ' ').replace('【IMG:%s】 ' % fn, ' ')
            new = new.replace('【IMG:%s】' % fn, ' ')
        new = re.sub(r'[ \t]{2,}', ' ', new).strip()
        if new != old:
            bak.append({'qid': qid, 'old': old, 'new': new})
    with open(r'E:\jin\netclass\data\backup\题干水印图_摘标记_%s.json' % ts2, 'w',
              encoding='utf-8') as f:
        json.dump(bak, f, ensure_ascii=False, indent=1)
    for x in bak:
        con.execute('UPDATE questions SET stem=? WHERE id=?', (x['new'], x['qid']))
    con.commit()
    print('摘标记 %d 题，备份 data\\backup\\题干水印图_摘标记_%s.json' % (len(bak), ts2))


if __name__ == '__main__':
    main()

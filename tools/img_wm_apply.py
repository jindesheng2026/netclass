# -*- coding: utf-8 -*-
"""按感知哈希确认水印模板，只摘「真同模板」的图标记（D249 方案 1 收尾）

尺寸相同不代表同一张图：162×54 有 3,683 张，可能混着别的内容。所以用 8×8
平均哈希再聚一次，只处理最大簇，且最大簇必须抽检到水印词。
"""
import argparse
import collections
import json
import os
import pickle
import re
import sqlite3
import sys
import time

sys.path.insert(0, r'E:\jin\netclass')
DB = r'E:\jin\netclass\data\app.db'
MEDIA = r'E:\jin\netclass\data\media'
PKL = r'E:\jin\netclass\data\_tpl_size.pkl'
IMG = re.compile(r'【IMG:([^】]+)】')
WM = re.compile(r'(www|http|\.com|\.cn|学科网|zxxk|菁优|组卷网|公众号|微信号|扫码|'
                r'版权所有|翻印|侵权|淘宝|京东|有限公司|教育科技|文化传播|题库软件)')

TPL_SIZES = [(162, 54), (380, 36), (247, 27), (205, 22), (233, 27)]

from PIL import Image
Image.MAX_IMAGE_PIXELS = 400000000


def ahash(p, s=8):
    try:
        with Image.open(p) as im:
            g = im.convert('L').resize((s, s), Image.BILINEAR)
            px = list(g.getdata())
    except Exception:
        return None
    avg = sum(px) / len(px)
    h = 0
    for i, v in enumerate(px):
        if v > avg:
            h |= (1 << i)
    return h


def ham(a, b):
    return bin(a ^ b).count('1')


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--apply', action='store_true')
    ap.add_argument('--maxd', type=int, default=6)
    a = ap.parse_args()

    size = pickle.load(open(PKL, 'rb'))
    chosen = []          # (rid, fn) 属于水印模板的图
    for wh in TPL_SIZES:
        members = sorted([k for k, v in size.items() if v == wh])
        hashes = {}
        for k in members:
            h = ahash(os.path.join(MEDIA, str(k[0]), k[1]))
            if h is not None:
                hashes[k] = h
        if not hashes:
            continue
        # 以第一张为参考聚类（同模板哈希相同，误差几个 bit）
        ref = hashes[members[0]] if members[0] in hashes else list(hashes.values())[0]
        clusters = collections.Counter()
        for k, h in hashes.items():
            clusters[h] += 1
        biggest = clusters.most_common(1)[0]
        # 只用最大簇（容差 2，64 bit 里差 2 才算同图）；容差放到 6 会把同尺寸
        # 的其它内容也吸进来（380×36 组内 1,072 张只用 286 张是同一个模板）
        keep = [k for k, h in hashes.items() if ham(h, biggest[0]) <= 2]
        print('%dx%d：组内 %d 张，最大哈希簇 %d 张，容差2内 %d 张（%.0f%%）'
              % (wh[0], wh[1], len(members), biggest[1], len(keep),
                 100.0 * len(keep) / max(1, len(members))), flush=True)
        if len(keep) < len(members) * 0.2:
            print('   —— 簇占比太低，本组不处置', flush=True)
            continue
        import imgocr
        ok = 0
        for k in keep[:2]:
            t = imgocr.ocr(os.path.join(MEDIA, str(k[0]), k[1])).get('text') or ''
            if WM.search(t.replace(' ', '')):
                ok += 1
        if ok < min(2, len(keep)):
            print('   —— 抽检 %d/%d 命中水印，本组不处置' % (ok, min(2, len(keep))), flush=True)
            continue
        chosen.extend(keep)

    print('确认水印图 %d 张' % len(chosen), flush=True)
    wmset = set(chosen)

    con = sqlite3.connect(DB, timeout=180)
    con.row_factory = sqlite3.Row
    con.execute('PRAGMA busy_timeout=180000')
    hits = []
    for r in con.execute("SELECT id qid, resource_id rid, stem FROM questions WHERE stem LIKE ?", ('%【IMG:%',)):
        for fn in IMG.findall(r['stem'] or ''):
            if (r['rid'], fn) in wmset:
                hits.append({'qid': r['qid'], 'rid': r['rid'], 'fn': fn, 'stem': r['stem']})
    print('受影响 题×图 %d，题 %d 道' % (len(hits), len({h['qid'] for h in hits})), flush=True)

    ts = time.strftime('%Y%m%d_%H%M%S')
    out = r'E:\jin\netclass\data\export\题干水印_确认_%s.csv' % ts
    with open(out, 'w', newline='', encoding='utf-8-sig') as f:
        import csv
        w = csv.writer(f)
        w.writerow(['题id', '卷id', '图', '题干摘要'])
        for h in hits:
            w.writerow([h['qid'], h['rid'], h['fn'], (h['stem'] or '').replace('\n', ' ')[:100]])
    print('清单:', out, flush=True)

    if not a.apply:
        print('（未写库；确认后加 --apply）', flush=True)
        return

    byq = collections.defaultdict(list)
    for h in hits:
        byq[h['qid']].append(h['fn'])
    bak = []
    for qid, fns in byq.items():
        row = con.execute('SELECT stem FROM questions WHERE id=?', (qid,)).fetchone()
        if not row:
            continue
        old = row['stem']
        new = old
        for fn in fns:
            new = new.replace(' 【IMG:%s】' % fn, ' ').replace('【IMG:%s】 ' % fn, ' ')
            new = new.replace('【IMG:%s】' % fn, ' ')
        new = re.sub(r'[ \t\u3000]{2,}', ' ', new).strip()
        if new != old:
            bak.append({'qid': qid, 'old': old, 'new': new})
    with open(r'E:\jin\netclass\data\backup\题干水印摘标记_%s.json' % ts, 'w', encoding='utf-8') as f:
        json.dump(bak, f, ensure_ascii=False, indent=1)
    for x in bak:
        con.execute('UPDATE questions SET stem=? WHERE id=?', (x['new'], x['qid']))
    con.commit()
    print('摘标记 %d 题，备份 data\\backup\\题干水印摘标记_%s.json' % (len(bak), ts), flush=True)


if __name__ == '__main__':
    main()

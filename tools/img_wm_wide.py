# -*- coding: utf-8 -*-
"""按老师口径扩面：OCR 文本命中 www / 题库 / 有限公司 / 公众号 的条状图，整组摘标记

范围：高度 ≤120 且 宽高比 ≥2.5 且出现 ≥5 次的尺寸组（条状/页眉/水印形态）。
每组抽 2 张 OCR，两张都命中关键词才认；再用 8×8 平均哈希取最大簇（容差 2），
只摘真同模板的图，避免同尺寸误伤。

用法：python tools\\img_wm_wide.py [--apply]
"""
import argparse
import collections
import csv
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

# 老师口径的关键词 + 同义（机构水印几乎都带这几类）
KW = re.compile(r'(www|http|\.com|\.cn|题库|有限公司|公众号|微信号|扫码|学科网|zxxk|'
                r'菁优|组卷网|21cnjy|版权所有|翻印|侵权|教育科技|文化传播)')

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
    ap.add_argument('--minh', type=int, default=120)
    ap.add_argument('--ratio', type=float, default=2.5)
    ap.add_argument('--mincount', type=int, default=5)
    a = ap.parse_args()

    size = pickle.load(open(PKL, 'rb'))
    cnt = collections.Counter(size.values())
    bywh = collections.defaultdict(list)
    for k, v in size.items():
        bywh[v].append(k)

    groups = [wh for wh, c in cnt.items()
              if wh[1] <= a.minh and c >= a.mincount and wh[0] / wh[1] >= a.ratio]
    groups.sort(key=lambda wh: -cnt[wh])
    print('条状尺寸组 %d 组 / %d 张（高≤%d, w/h≥%.1f, ≥%d 次）'
          % (len(groups), sum(cnt[g] for g in groups), a.minh, a.ratio, a.mincount), flush=True)

    import imgocr
    chosen = []
    hit_groups = 0
    for gi, wh in enumerate(groups, 1):
        members = bywh[wh]
        if len(members) < a.mincount:
            continue
        probe = [members[0], members[len(members) // 2]]
        texts = []
        ok = 0
        for k in probe:
            t = imgocr.ocr(os.path.join(MEDIA, str(k[0]), k[1])).get('text') or ''
            texts.append(t)
            if KW.search(t.replace(' ', '')):
                ok += 1
        if ok < len(probe):
            if gi % 200 == 0:
                print('  %d/%d 组，命中 %d 组' % (gi, len(groups), hit_groups), flush=True)
            continue
        hs = {}
        for k in members:
            h = ahash(os.path.join(MEDIA, str(k[0]), k[1]))
            if h is not None:
                hs[k] = h
        clusters = collections.Counter(hs.values())
        if not clusters:
            continue
        big = clusters.most_common(1)[0]
        keep = [k for k, h in hs.items() if ham(h, big[0]) <= 2]
        if len(keep) < len(members) * 0.6:
            print('  %dx%d 抽检命中但簇散（%d/%d），跳过  %r'
                  % (wh[0], wh[1], len(keep), len(members), texts[0][:40]), flush=True)
            continue
        hit_groups += 1
        chosen.extend(keep)
        print('  水印组 %dx%d：%d/%d 张  %r' % (wh[0], wh[1], len(keep), len(members), texts[0][:60]), flush=True)
        if gi % 200 == 0:
            print('  %d/%d 组，命中 %d 组' % (gi, len(groups), hit_groups), flush=True)

    print('\n命中 %d 组，确认水印图 %d 张' % (hit_groups, len(chosen)), flush=True)
    wmset = set(chosen)

    con = sqlite3.connect(DB, timeout=180)
    con.row_factory = sqlite3.Row
    con.execute('PRAGMA busy_timeout=180000')
    hits = []
    for r in con.execute("SELECT id qid, resource_id rid, stem FROM questions WHERE stem LIKE ?", ('%【IMG:%',)):
        for fn in IMG.findall(r['stem'] or ''):
            if (r['rid'], fn) in wmset:
                hits.append({'qid': r['qid'], 'rid': r['rid'], 'fn': fn, 'stem': r['stem']})
    nq = len({h['qid'] for h in hits})
    print('受影响 题×图 %d，题 %d 道' % (len(hits), nq), flush=True)

    ts = time.strftime('%Y%m%d_%H%M%S')
    out = r'E:\jin\netclass\data\export\题干水印_扩面_%s.csv' % ts
    with open(out, 'w', newline='', encoding='utf-8-sig') as f:
        w = csv.writer(f)
        w.writerow(['题id', '卷id', '图', '题干摘要'])
        for h in hits:
            w.writerow([h['qid'], h['rid'], h['fn'], (h['stem'] or '').replace('\n', ' ')[:100]])
    print('清单:', out, flush=True)

    if not a.apply:
        print('（未写库；加 --apply 执行）', flush=True)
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
    with open(r'E:\jin\netclass\data\backup\题干水印扩面_%s.json' % ts, 'w', encoding='utf-8') as f:
        json.dump(bak, f, ensure_ascii=False, indent=1)
    for x in bak:
        con.execute('UPDATE questions SET stem=? WHERE id=?', (x['new'], x['qid']))
    con.commit()
    print('摘标记 %d 题，备份 data\\backup\\题干水印扩面_%s.json' % (len(bak), ts), flush=True)


if __name__ == '__main__':
    main()

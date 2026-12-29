# -*- coding: utf-8 -*-
"""水印模板判定与处置：按尺寸组抽 OCR → 整组判水印 → 摘图标记（D249 方案 1）

依赖 img_size_scan.py 产出的 data\\_tpl_size.json。
只处理「高度 ≤70 且出现 ≥3 次」的尺寸组 —— 水印条都是同一张模板反复插。
"""
import argparse
import collections
import csv
import json
import os
import re
import sqlite3
import sys
import time

sys.path.insert(0, r'E:\jin\netclass')
DB = r'E:\jin\netclass\data\app.db'
MEDIA = r'E:\jin\netclass\data\media'
TPL = r'E:\jin\netclass\data\_tpl_size.json'
IMG = re.compile(r'【IMG:([^】]+)】')

WM = re.compile(r'(www|http|\.com|\.cn|学科网|zxxk|菁优|组卷网|公众号|微信号|扫码|'
                r'版权所有|翻印|侵权|淘宝|京东|有限公司|教育科技|文化传播|题库软件)')


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--apply', action='store_true')
    ap.add_argument('--minh', type=int, default=70)
    ap.add_argument('--mincount', type=int, default=5)
    ap.add_argument('--top', type=int, default=60)
    a = ap.parse_args()

    import pickle
    pkl = TPL.replace('.json', '.pkl')
    if os.path.exists(pkl):
        size = pickle.load(open(pkl, 'rb'))
    else:
        d = json.load(open(TPL, encoding='utf-8'))
        size = {}
        for k, v in d['size'].items():
            rid, fn = k.split('|', 1)
            size[(int(rid), fn)] = tuple(v)
    cnt = collections.Counter(size.values())
    groups = [(wh, c) for wh, c in cnt.items() if wh[1] <= a.minh and c >= a.mincount]
    groups.sort(key=lambda x: -x[1])
    groups = groups[:a.top]
    print('高度≤%d 且出现≥%d 次的尺寸组：取前 %d 组' % (a.minh, a.mincount, len(groups)), flush=True)

    import imgocr
    tpl_wm = {}
    for wh, c in groups:
        members = [k for k, v in size.items() if v == wh][:3]
        texts = []
        for k in members:
            p = os.path.join(MEDIA, str(k[0]), k[1])
            texts.append((imgocr.ocr(p).get('text') or '').strip())
        vote = sum(1 for t in texts if WM.search(t.replace(' ', '')))
        if vote >= 2:
            tpl_wm[wh] = texts[0]
            print('  水印模板 %dx%d（%d 张）: %r' % (wh[0], wh[1], c, texts[0][:60]))

    print('\n判定水印模板 %d 组' % len(tpl_wm))

    # 命中模板的图 → 引用它的题
    con = sqlite3.connect(DB, timeout=180)
    con.row_factory = sqlite3.Row
    con.execute('PRAGMA busy_timeout=180000')
    hits = []
    seen = set()
    for r in con.execute("SELECT id qid, resource_id rid, stem FROM questions WHERE stem LIKE ?", ('%【IMG:%',)):
        for fn in IMG.findall(r['stem'] or ''):
            wh = size.get((r['rid'], fn))
            if wh and wh in tpl_wm and (r['qid'], fn) not in seen:
                seen.add((r['qid'], fn))
                hits.append({'qid': r['qid'], 'rid': r['rid'], 'fn': fn,
                             'wh': '%dx%d' % wh, 'text': tpl_wm[wh], 'stem': r['stem']})
    print('受影响 题×图 %d 条，涉及题 %d 道' % (len(hits), len({h['qid'] for h in hits})))

    ts = time.strftime('%Y%m%d_%H%M%S')
    out = r'E:\jin\netclass\data\export\题干水印模板_%s.csv' % ts
    with open(out, 'w', newline='', encoding='utf-8-sig') as f:
        w = csv.writer(f)
        w.writerow(['题id', '卷id', '图', '尺寸', 'OCR模板文本', '题干摘要'])
        for h in hits:
            w.writerow([h['qid'], h['rid'], h['fn'], h['wh'], h['text'][:80],
                        (h['stem'] or '').replace('\n', ' ')[:80]])
    print('清单:', out)

    if not a.apply:
        print('（未写库；确认后加 --apply）')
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
    print('摘标记 %d 题，备份 data\\backup\\题干水印摘标记_%s.json' % (len(bak), ts))


if __name__ == '__main__':
    main()

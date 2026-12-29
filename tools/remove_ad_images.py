# -*- coding: utf-8 -*-
"""从题库中清除指定的广告图（按文件名清单）。

1. 题干/选项里的 【IMG:xxx】 / 【FIG:xxx】 标记删掉；
2. questions.images 里对应项去掉；
3. 图片文件移到 data/media_ads_removed/ 备份（不直接删）。

输入：data/_ad_files.json（tools/find_image.py 产出的路径列表）
用法：python tools/remove_ad_images.py [dry|run]
"""
import csv
import json
import os
import re
import shutil
import sqlite3
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from config import DB_PATH  # noqa: E402

BAK = 'data/media_ads_removed'


def main(mode='dry'):
    files = json.load(open('data/_ad_files.json', encoding='utf-8'))
    by_dir = {}
    for p in files:
        rid = os.path.basename(os.path.dirname(p))
        by_dir.setdefault(rid, []).append(os.path.basename(p))

    conn = sqlite3.connect(DB_PATH, timeout=60)
    conn.row_factory = sqlite3.Row
    bak, report = [], []
    n_q = 0
    for rid, fns in by_dir.items():
        if not rid.isdigit():
            continue
        rows = conn.execute("SELECT id, stem, options, images FROM questions WHERE resource_id=?",
                            (int(rid),)).fetchall()
        for r in rows:
            s = r['stem'] or ''
            o = r['options'] or ''
            imgs = r['images'] or ''
            new_s, new_o = s, o
            touched = False
            for fn in fns:
                for pre in ('IMG', 'FIG'):
                    mk = '【%s:%s】' % (pre, fn)
                    if mk in new_s:
                        new_s = new_s.replace(mk, '')
                        touched = True
                    if mk in new_o:
                        new_o = new_o.replace(mk, '')
                        touched = True
                if fn in imgs:
                    touched = True
            if not touched:
                continue
            try:
                arr = json.loads(imgs or '[]')
            except Exception:
                arr = []
            arr2 = [x for x in arr if os.path.basename(str(x)) not in fns]
            new_imgs = json.dumps(arr2, ensure_ascii=False)
            new_s = re.sub(r'\n{3,}', '\n\n', new_s).strip()
            n_q += 1
            bak.append({'id': r['id'], 'stem': s, 'options': o, 'images': imgs})
            report.append((r['id'], rid, '题干' if s != new_s else '', '选项' if o != new_o else ''))
            if mode == 'run':
                conn.execute('UPDATE questions SET stem=?, options=?, images=? WHERE id=?',
                             (new_s, new_o, new_imgs, r['id']))
    if mode == 'run':
        conn.commit()
    conn.close()

    moved = 0
    for p in files:
        if not os.path.exists(p):
            continue
        if mode == 'run':
            rel = os.path.relpath(p, 'data/media')
            dst = os.path.join(BAK, rel)
            os.makedirs(os.path.dirname(dst), exist_ok=True)
            shutil.move(p, dst)
        moved += 1

    base = os.path.dirname(DB_PATH)
    with open(os.path.join(base, '_ad_img_bak.json'), 'w', encoding='utf-8') as f:
        json.dump(bak, f, ensure_ascii=False)
    with open(os.path.join(base, '广告图清除_清单.csv'), 'w', encoding='utf-8-sig', newline='') as f:
        w = csv.writer(f)
        w.writerow(['题ID', '卷ID', '改动位置'])
        w.writerows(report)
    print('%s：清理题 %d 道，涉及文件 %d 个，备份 %s' % (mode, n_q, moved, BAK))


if __name__ == '__main__':
    main(sys.argv[1] if len(sys.argv) > 1 else 'dry')

# -*- coding: utf-8 -*-
u"""空根号 / 空分式补救：这 310 题的分子分母是 PDF 里的矢量图形，抽文本只剩 `√()`、`( )/( )`。
抽取层补不出来，改走「原卷题块图」——stem 换成原卷摘要 + 【FIG:】，老师端/打印端看原卷，
学生端标「需看图」。判据严格只收「明确空掉」的形态，不碰可读的 (2)/(3)。

用法：
  python _rad_frac_rescue.py [--apply] [--limit N] [--preview N]
"""
import argparse
import os
import re
import shutil
import sqlite3
import sys
import time

sys.stdout.reconfigure(encoding='utf-8')
sys.path.insert(0, r"E:\jin\netclass")
import parser as P

DB = r"E:\jin\netclass\data\app.db"
MEDIA = r"E:\jin\netclass\data\media"

RE_RAD = re.compile(u'√\\s*\\(\\s*\\)')
# 只收「分子或分母整块为空」的分式，不碰 (1)/(2) 这种可读形态、也不碰 (/ ) 填空占位
RE_FRAC = re.compile(u'\\(\\s*\\)\\s*/|/\\s*\\(\\s*\\)')
HAN = re.compile(u'[\u4e00-\u9fff]{4,}')
FFFD = chr(65533)


def hit(s):
    s = s or ''
    if RE_RAD.search(s):
        return '空根号'
    if RE_FRAC.search(s):
        return '空分式'
    return None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--apply', action='store_true')
    ap.add_argument('--limit', type=int, default=0)
    ap.add_argument('--preview', type=int, default=0)
    a = ap.parse_args()

    conn = sqlite3.connect(DB)
    conn.row_factory = sqlite3.Row
    rows = conn.execute("SELECT q.id, q.resource_id, q.seq, q.stem, q.images, r.path, r.ext "
                        "FROM questions q JOIN resources r ON r.id=q.resource_id "
                        "WHERE q.pickable=1 AND q.resource_id IS NOT NULL").fetchall()
    cand = [(r, hit(r['stem'])) for r in rows]
    cand = [c for c in cand if c[1] and (r_ext_pdf(c[0]))]
    if a.limit:
        cand = cand[:a.limit]
    print(u"候选 %d 题（%d 卷）" % (len(cand), len({c[0]['resource_id'] for c in cand})))

    import pymupdf
    import collections
    by_vol = collections.defaultdict(list)
    for r, k in cand:
        by_vol[r['resource_id']].append((r, k))

    done, miss = [], 0
    for rid, items in by_vol.items():
        path = items[0][0]['path']
        if not path or not os.path.exists(path):
            miss += len(items)
            continue
        try:
            doc = pymupdf.open(path)
        except Exception as e:
            print(u"S %s 打不开 %s" % (rid, e))
            miss += len(items)
            continue
        blocks = P._pdf_blocks(doc)
        if not blocks:
            doc.close()
            miss += len(items)
            continue
        for r, kind in items:
            b = blocks.get(r['seq'])
            if not b:
                miss += 1
                continue
            bt = b.get('text') or ''
            # 防错题：原 stem 里的汉字片段必须能在该题块文本里找到
            hs = HAN.findall(r['stem'] or '')
            if hs and not any(h[:8] in bt for h in hs):
                miss += 1
                continue
            pg = doc[b['pno']]
            h = pg.rect.height - 6
            rect = pymupdf.Rect(b['x0'], max(6, b['y0'] - 2), b['x1'], min(b['y1'], h))
            if rect.height < 16 or rect.width < 60:
                miss += 1
                continue
            fn = 'rx_%d_%d.png' % (rid, r['seq'])
            out = os.path.join(MEDIA, str(rid), fn)
            os.makedirs(os.path.dirname(out), exist_ok=True)
            if not os.path.exists(out):
                pg.get_pixmap(clip=rect, dpi=220).save(out)
            new_stem = (P._stem_preview(bt) + u' 【FIG:%s】' % fn).strip().replace(FFFD, u'□')
            done.append((r['id'], rid, r['stem'], new_stem, fn, r['images'] or ''))
            if a.preview and len(done) <= a.preview:
                print(u"--- q%s [%s]" % (r['id'], kind))
                print(u"    旧: %s" % (r['stem'] or '')[:80].replace('\n', ' '))
                print(u"    新: %s" % new_stem[:90])
                print(u"    图: %s" % out)
        doc.close()

    print(u"== 可补救 %d 题，跳过 %d ==" % (len(done), miss))
    if not a.apply:
        print(u"（dry run）")
        return
    at = time.strftime('%Y-%m-%d %H:%M:%S')
    conn.execute("CREATE TABLE IF NOT EXISTS _rad_frac_bak(qid INTEGER PRIMARY KEY, rid INTEGER,"
                 " old_stem TEXT, new_stem TEXT, fig TEXT, at TEXT)")
    conn.executemany("INSERT OR REPLACE INTO _rad_frac_bak VALUES(?,?,?,?,?,?)",
                     [(d[0], d[1], d[2], d[3], d[4], at) for d in done])
    for qid, rid, os_, ns, fn, imgs in done:
        conn.execute("UPDATE questions SET stem=?, images=? WHERE id=?",
                     (ns, (imgs + ',' + fn if imgs else fn), qid))
    conn.commit()
    print(u"已改 %d 题（_rad_frac_bak 可回滚，图在 data/media/<卷ID>/）" % len(done))


def r_ext_pdf(r):
    return (r['ext'] or '').lower() in ('.pdf', 'pdf')


if __name__ == '__main__':
    main()

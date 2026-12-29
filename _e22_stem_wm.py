# -*- coding: utf-8 -*-
"""D419 扫描 stem/options/analysis 里的水印图（多进程，只读）
按引用路径判断：只有「宽扁图」(h<=95, 宽高比>=4.0) 才取 md5 与已知水印集合比对。
输出 data/export/字段水印_<ts>.json
"""
import os, re, json, time, sqlite3, hashlib, collections, multiprocessing as mp
from PIL import Image

IMG = re.compile(r"【IMG:([^】]*)】")
MEDIA = os.path.join('data', 'media')
WM_JSON = os.path.join('data', 'export', '_e20_short_imgs.json')


def scan_chunk(paths):
    out = {}
    for rid, fn in paths:
        p = os.path.join(MEDIA, str(rid), fn)
        try:
            w, h = Image.open(p).size
        except Exception:
            continue
        if h <= 95 and w / max(h, 1) >= 4.0:
            try:
                out['%s|%s' % (rid, fn)] = hashlib.md5(open(p, 'rb').read()).hexdigest()
            except Exception:
                pass
    return out


def main():
    wm = {json.load(open(WM_JSON, encoding='utf-8'))['%02d' % i]['md5'] for i in range(4, 12)}
    conn = sqlite3.connect(os.path.join('data', 'app.db'))
    conn.execute('PRAGMA busy_timeout=900000')
    t0 = time.time()
    rows = conn.execute(
        "SELECT id, resource_id, coalesce(stem,''), coalesce(options,''), coalesce(analysis,'') "
        "FROM questions WHERE stem LIKE '%【IMG:%' OR options LIKE '%【IMG:%' OR analysis LIKE '%【IMG:%'"
    ).fetchall()
    print('候选题', len(rows), flush=True)

    uniq, qrefs = [], []
    seen = set()
    for qid, rid, stem, opt, ana in rows:
        for field, txt in (('stem', stem), ('options', opt), ('analysis', ana)):
            for fn in IMG.findall(txt):
                qrefs.append((qid, rid, field, fn))
                k = (rid, fn)
                if k not in seen:
                    seen.add(k)
                    uniq.append(k)
    print('引用总数', len(qrefs), '唯一图', len(uniq), '用时', int(time.time() - t0), 's', flush=True)

    chunk = 40000
    tasks = [uniq[i:i + chunk] for i in range(0, len(uniq), chunk)]
    wide = {}
    with mp.Pool(8) as pool:
        for n, res in enumerate(pool.imap_unordered(scan_chunk, tasks), 1):
            wide.update(res)
            if n % 10 == 0:
                print('块', n, '/', len(tasks), '宽扁', len(wide), '用时', int(time.time() - t0), 's', flush=True)
    print('宽扁图', len(wide), flush=True)

    cnt = collections.Counter()
    hits = []
    for qid, rid, field, fn in qrefs:
        h = wide.get('%s|%s' % (rid, fn))
        if h and h in wm:
            cnt[field] += 1
            hits.append(dict(qid=qid, rid=rid, field=field, fn=fn))

    ts = time.strftime('%Y%m%d_%H%M')
    fp = os.path.join('data', 'export', '字段水印_%s.json' % ts)
    json.dump(dict(at=ts, agg=dict(cnt), hits=hits, wide=wide),
              open(fp, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print('命中', dict(cnt), '唯一水印图', sum(1 for v in wide.values() if v in wm),
          '文件', fp, '总用时', int(time.time() - t0), 's', flush=True)


if __name__ == '__main__':
    main()

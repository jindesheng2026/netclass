# -*- coding: utf-8 -*-
"""入库校验：公式符号在位（根号族）
背景：数学 PDF 里 √ / | 常常不是字符，而是矢量图元或被切成整块公式图。
文本层抽出来就只剩「2024-m + m-2025」这种裸断裂式子。
本模块在入库时判定：题干一个 √ 都没有、也没有图兜底，而原卷该题号区间里
确实存在矢量根号 → formula_lost，出池（宁缺勿错）。

实现要点：整卷一次扫 drawings，按「题号行 y → 下一个题号行 y」划带，
避免逐题重新打开 PDF（每卷 60 题会慢到 3 分钟）。
"""
import os
import re

import pymupdf

import symcheck

_START = re.compile(u'^(\\d{1,3})[．.、]')
_CN = re.compile(u'[\u4e00-\u9fff]')


def _cand(q):
    """候选：题干一个 √ 都没有，也没有图兜底，题干有实质汉字。"""
    s = q.get('stem') or u''
    if u'√' in s:
        return False
    if len(_CN.findall(s)) < 8:
        return False
    # 「下列/以下…正确的是」这类题，根号在选项里，题干本来就没有
    if re.match(u'^(下列|以下|下面|式中)', s.strip()) and len(_CN.findall(s)) <= 22:
        return False
    _im = q.get('images') or u''
    if isinstance(_im, (list, tuple)):
        _im = u' '.join(str(x) for x in _im)
    im = str(_im).strip()
    if im and im not in (u'[]', u'null', u'None', u'{}'):
        return False
    return True


_OPT = re.compile(u'^[A-DＡ-Ｄ][．.、]')


def _page_starts(pg):
    """页面上的题号行：[(seq, cy)]，跳过页眉页脚 8% 区域"""
    H = pg.rect.height
    out = []
    for blk in pg.get_text('dict')['blocks']:
        if blk.get('type') != 0:
            continue
        for ln in blk['lines']:
            t = u''.join(sp['text'] for sp in ln['spans']).strip()
            m = _START.match(t)
            if not m:
                continue
            cy = (ln['bbox'][1] + ln['bbox'][3]) / 2
            if cy < H * 0.06 or cy > H * 0.96:
                continue
            out.append((int(m.group(1)), cy))
    out.sort(key=lambda z: z[1])
    return out


def _page_opts(pg):
    """页面上的选项行 y：只要题干区，不要选项区里的根号"""
    H = pg.rect.height
    out = []
    for blk in pg.get_text('dict')['blocks']:
        if blk.get('type') != 0:
            continue
        for ln in blk['lines']:
            t = u''.join(sp['text'] for sp in ln['spans']).strip()
            if not _OPT.match(t):
                continue
            cy = (ln['bbox'][1] + ln['bbox'][3]) / 2
            if H * 0.06 <= cy <= H * 0.96:
                out.append(cy)
    out.sort()
    return out


def sym_counts(doc):
    """整卷统计：{seq: (题干区内矢量根号数, 该带文本)}"""
    res = {}
    for i in range(doc.page_count):
        pg = doc[i]
        rad, _ab = symcheck.page_syms(pg)
        if not rad:
            continue
        H = pg.rect.height
        lines = []
        for blk in pg.get_text('dict')['blocks']:
            if blk.get('type') != 0:
                continue
            for ln in blk['lines']:
                t = u''.join(sp['text'] for sp in ln['spans'])
                lines.append(((ln['bbox'][1] + ln['bbox'][3]) / 2, t))
        lines.sort(key=lambda z: z[0])
        starts, opts = [], []
        for cy, t in lines:
            if not (H * 0.06 <= cy <= H * 0.96):
                continue
            st = t.strip()
            m = _START.match(st)
            if m:
                starts.append((int(m.group(1)), cy))
            elif _OPT.match(st):
                opts.append(cy)
        for k, (seq, cy) in enumerate(starts):
            a = cy - 11
            b = (starts[k + 1][1] - 5) if k + 1 < len(starts) else H - 10
            oy = [y for y in opts if a + 2 <= y < b]
            bq = (min(oy) - 3) if oy else b
            n = sum(1 for (x0, x1, y, bb) in rad if a <= y < bq)
            if n:
                txt = u' '.join(t for y, t in lines if a <= y <= b)
                prev = res.get(seq)
                if prev:
                    res[seq] = (prev[0] + n, prev[1] + u' ' + txt)
                else:
                    res[seq] = (n, txt)
    return res


def apply(conn, rid, qs, qids, flag='formula_lost', source='symgate', dry=False,
          out_of_pool=False):
    """默认只打提示标记，不动 pickable。
    按题号 y 带扫描的定位噪声大（目视 12 条只 3 条真），自动出池会误伤，
    所以 out_of_pool 必须显式 True 才改状态。"""
    row = conn.execute("select path from resources where id=?", (rid,)).fetchone()
    if not row or not row[0] or not str(row[0]).lower().endswith('.pdf'):
        return [] if dry else 0
    path = row[0]
    if not os.path.exists(path):
        return [] if dry else 0
    cand = [(qids[i], q) for i, q in enumerate(qs) if _cand(q)]
    if not cand:
        return [] if dry else 0
    doc = pymupdf.open(path)
    try:
        counts = sym_counts(doc)
    finally:
        doc.close()
    if not counts:
        return [] if dry else 0
    hits = []
    for qid, q in cand:
        seq = q.get('seq')
        val = counts.get(seq) if seq else None
        if not val:
            continue
        n, band = val
        # 题干汉字必须真在这条带子里（防题号切块切到邻题）
        oc = _CN.findall(q.get('stem') or u'')
        if not oc:
            continue
        from collections import Counter
        A = Counter(oc)
        B = Counter(_CN.findall(band))
        cov = sum(min(A[k], B[k]) for k in A) / float(len(oc))
        if cov < 0.6:
            continue
        hits.append((qid, u'卷面 %d 个根号，题干 0 个且无图兜底（覆盖 %.2f）' % (n, cov)))
    if not hits:
        return [] if dry else 0
    if dry:
        return hits
    import time
    import qa
    qa.ensure_table(conn)
    tn = time.strftime('%Y-%m-%d %H:%M:%S')
    conn.executemany(
        "INSERT INTO quality_flags(qid,rid,flag,sev,detail,detected_at,source)"
        " VALUES(?,?,?,?,?,?,?) ON CONFLICT(qid,flag) DO UPDATE SET"
        " sev=excluded.sev, detail=excluded.detail, detected_at=excluded.detected_at,"
        " source=excluded.source, active=1",
        [(qid, rid, flag, 1 if out_of_pool else 0, det, tn, source) for qid, det in hits])
    if out_of_pool:
        conn.executemany('UPDATE questions SET pickable=0 WHERE id=?',
                         [(qid,) for qid, _ in hits])
    return len(hits)

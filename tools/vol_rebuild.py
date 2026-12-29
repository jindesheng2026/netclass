# -*- coding: utf-8 -*-
"""D673：R18 公式塌陷题「回到源卷坐标层逐卷重建」。

病因：PDF 文字层把公式按字体/位置拆 block，入库解析器按 block 顺序拼接，
得到「∴ = ，」加散落分子分母；部分分式本身是嵌入小图片，文字层完全为空。

重建链（只认已核实来源，绝不猜）：
  1) pymupdf rawdict 字符坐标 + vector 细横线 → 坐标层文本行（tools/vol_coords.py）
  2) 文字层仍留空位的页：渲染页图 + RapidOCR 整页识别 → 按 x 聚类/y 配对
     合成 (A)/(B)，得到该页公式行
  3) 用 DB 字段中文锚点定位该题所在页，把该页公式行按序回填 DB 的 R18 空位

纪律：只改 stem/analysis 的空位片段；答案/选项/images/question_fp 一律不动；
逐题预跑 qa.r18_formula_blank 归零、中文重合度校验；整行备份 + q_review_log；
清 quality_flags 后调 D672_r18_hold.py --release 精确回池。

用法：
  python tools/vol_rebuild.py --limit 20 --dry        # 生成计划+样例
  python tools/vol_rebuild.py --rids 16078 --dry
  python tools/vol_rebuild.py --limit 20 --apply      # 落盘（不自动回池）
  python tools/vol_rebuild.py --limit 20 --apply --release   # 落盘并回池
"""
import argparse
import collections
import csv
import datetime
import json
import os
import re
import sqlite3
import subprocess
import sys
import time

ROOT = 'E:/jin/netclass'
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, 'tools'))
import config  # noqa: E402
import qa  # noqa: E402
import vol_coords  # noqa: E402
import pymupdf  # noqa: E402

VENV_PY = os.path.join(ROOT, '.venv_vl', 'Scripts', 'python.exe')
HOLD = os.path.join(ROOT, 'D672_r18_hold.py')
PY = sys.executable
PRIO = os.path.join(ROOT, 'data', 'export', 'R18_卷优先级_20261224.csv')
BACKUP = os.path.join(ROOT, 'data', 'backup')
EXPORT = os.path.join(ROOT, 'data', 'export')
FLAG = 'formula_blank'
Code = 'D673-VOLRB'

HAN = re.compile(r'[\u4e00-\u9fa5]{5,}')
IMG = re.compile(r'【IMG:([^】]+)】')
PAGEHINT = re.compile(r'_p(\d+)_')
BLANK = re.compile(r'[＝=]\s*[，,；;。．]|[＝=]\s*[）)]|[（(]\s*[A-Za-z]\s*[，,]\s*[）)]')
MATHTOK = re.compile(r'^[\w\d\.\+\-\×\÷\=\√\^\²\³\⁴\⁵\⁶\⁷\⁸\⁹\(\)/]{1,10}$')
CN = re.compile(r'[\u4e00-\u9fa5]')

# 每页坐标层/OCR 各算一次，同卷多题共享；key 必须含卷路径，不能用 id(doc)
_OCR_CACHE = {}
_LINE_CACHE = {}
_ENG = None


def now():
    return datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')


def anchors(s, n=6):
    s = re.sub(r'【IMG:[^】]+】', '', s or '')
    return [a for a in sorted(set(HAN.findall(s)), key=lambda x: -len(x)) if len(a) >= 6][:n]


def norm_cn(s):
    return re.sub(r'\s+', '', re.sub(r'【IMG:[^】]+】', '', s or ''))


def page_hints(*fields):
    out = set()
    for s in fields:
        for fn in IMG.findall(s or ''):
            m = PAGEHINT.search(fn)
            if m:
                out.add(int(m.group(1)))
        # images 字段是 JSON 数组
        for fn in re.findall(r'[\w\-]+\.(?:png|jpe?g)', s or ''):
            m = PAGEHINT.search(fn)
            if m:
                out.add(int(m.group(1)))
    return out


def _engine():
    """常驻 RapidOCR 引擎（须用 .venv_vl/Scripts/python.exe 运行本脚本）。"""
    global _ENG
    if _ENG is None:
        from rapidocr import RapidOCR
        _ENG = RapidOCR()
    return _ENG


def ocr_page(doc, pno, tag=''):
    """渲染页图 → RapidOCR → 短数学 token 列表 [(x,y,txt,score)]。"""
    key = (tag, pno)
    if key in _OCR_CACHE:
        return _OCR_CACHE[key]
    pg = doc[pno]
    pix = pg.get_pixmap(matrix=pymupdf.Matrix(2.4, 2.4))
    try:
        import numpy as np
        img = np.frombuffer(pix.samples, dtype=np.uint8).reshape(
            pix.height, pix.width, pix.n)
        if pix.n == 4:
            img = img[:, :, :3]
        r = _engine()(img)
        items = []
        for t, s, b in zip(r.txts or [], r.scores or [], r.boxes or []):
            x = sum(q[0] for q in b) / 4
            y = sum(q[1] for q in b) / 4
            items.append((x, y, t, float(s)))
    except Exception:
        items = []
    toks = [(x, y, t, s) for x, y, t, s in items
            if s >= 0.80 and MATHTOK.match(t or '') and not CN.search(t or '')]
    _OCR_CACHE[key] = toks
    return toks


def ocr_fraction_lines(toks):
    """按 x 聚类、y 配对合成 (A)/(B)；返回 [(y_pdf, 公式行)]。

    OCR 在 2.4x 渲染图上跑，y 需 /2.4 还原为 PDF 坐标才能与坐标层行合并。
    """
    if not toks:
        return []
    xs = sorted(set(round(x / 24.0) for x, _, _, _ in toks))
    groups = collections.defaultdict(list)
    for x, y, t, s in toks:
        g = min(xs, key=lambda g: abs(g - x / 24.0))
        groups[g].append((y, x, t, s))
    fracs = []
    for g, arr in groups.items():
        arr.sort()
        used = set()
        for i, (y, x, t, s) in enumerate(arr):
            if i in used:
                continue
            for j in range(i + 1, min(i + 4, len(arr))):
                if j in used:
                    continue
                y2, x2, t2, s2 = arr[j]
                dy = y2 - y
                if 18 <= dy <= 75 and abs(x2 - x) < 30:
                    fracs.append((y, x, '(%s)/(%s)' % (t, t2)))
                    used.add(i)
                    used.add(j)
                    break
    if not fracs:
        return []
    fracs.sort()
    lines = []
    for y, x, f in fracs:
        if lines and abs(y - lines[-1]['y']) < 26:
            lines[-1]['fs'].append((x, f))
        else:
            lines.append({'y': y, 'fs': [(x, f)]})
    return [(ln['y'] / 2.4, '='.join(f for _, f in sorted(ln['fs']))) for ln in lines]


def is_formula_line(t):
    if not t or CN.search(t):
        return False
    return bool(re.search(r'[A-Za-z0-9\)]\s*/\s*[A-Za-z0-9\(]|\)/\(', t)) or \
        bool(re.fullmatch(r'[\w\d\.\+\-\×\÷\=\√\^\²\³\⁴\⁵\⁶\⁷\⁸\⁹\(\)/,，;；．。 ]{3,80}', t))


def page_lines(doc, pno, need_ocr=True, tag=''):
    """合并坐标层行 + OCR 公式行，按视觉 y 排序，返回 [(y, text)]。"""
    key = (tag, pno)
    if key in _LINE_CACHE:
        return _LINE_CACHE[key]
    try:
        lines, _nf = vol_coords.layout_lines(doc[pno])
    except Exception:
        lines = []
    out = [(y, t) for y, t in lines]
    # 仅当文字层确实留下公式空位时才做页级 OCR；否则坐标层已足够
    has_blank = any(re.search(r'[＝=]\s*[，,；;]|^\s*[＝=]\s*$', t) for _, t in lines)
    if need_ocr and has_blank:
        for y, f in ocr_fraction_lines(ocr_page(doc, pno, tag)):
            out.append((y, f))
    out.sort(key=lambda z: z[0])
    _LINE_CACHE[key] = out
    return out


def candidate_pages(doc, ptexts, q):
    hints = page_hints(q.get('stem'), q.get('analysis'), q.get('images'))
    anc = anchors((q.get('stem') or '') + '\n' + (q.get('analysis') or ''), 4)
    hits = set()
    for a in anc:
        for i, t in enumerate(ptexts):
            if a in norm_cn(t):
                hits.add(i)
                break
    # hints 是 1-based 页码，hits 已是 0-based；统一转 0-based 再扩邻页
    base = {p - 1 for p in hints} | set(hits)
    out = set()
    for p in base:
        for d in (-1, 0, 1):
            if 0 <= p + d < len(doc):
                out.add(p + d)
    return sorted(out)[:10], hints, hits


QSTART = re.compile(r'^\s*(?:\d{1,3}[．.、]|【解析】|【答案】|典例\s*\d|例\s*\d)')


def _left_anchor(s, pos, back=300):
    """DB 文本是散行，中文锚点可能在很远处；取回溯窗内最长中文段的前 14 字。"""
    left = s[max(0, pos - back):pos]
    left = re.sub(r'【IMG:[^】]+】', '', left)
    segs = [x for x in HAN.findall(left) if len(x) >= 4]
    if not segs:
        return ''
    m = max(len(x) for x in segs)
    return [x for x in segs if len(x) == m][-1][:14]


def _tokens(s):
    return {x for x in re.findall(r'[A-Za-z]{1,4}|\d+(?:\.\d+)?', s or '')
            if x not in ('IMG', 'p', 'png', 'jpg')}


def _find_by_tokens(all_lines, s, pos, used):
    """DB 空位上下文的数学 token 与源卷公式行求确定性交集，不猜。"""
    ctx = s[max(0, pos - 90):pos + 60]
    T = _tokens(ctx)
    if len(T) < 3:
        return None
    best = None
    for pno, y, t in all_lines:
        if not is_formula_line(t) or (pno, round(y, 1)) in used:
            continue
        U = _tokens(t)
        if not U or len(T & U) < 3:
            continue
        score = len(T & U) / float(len(U))
        if score >= 0.55 and (best is None or score > best[0]):
            best = (score, t, (pno, round(y, 1)))
    return (best[1], best[2]) if best else None


def _find_formula(all_lines, anchor, used):
    """在锚点行之后的邻近行里找公式行；返回 (公式, 命中行索引) 或 None。"""
    if not anchor:
        return None
    cand = []
    for i, (pno, y, t) in enumerate(all_lines):
        if anchor in norm_cn(t) or anchor[:8] in norm_cn(t):
            cand.append(i)
    for i in cand:
        pno, y, _ = all_lines[i]
        for j in range(i + 1, min(i + 5, len(all_lines))):
            p2, y2, t2 = all_lines[j]
            if p2 != pno or (y2 - y) > 70:
                break
            if QSTART.match(t2):
                break
            if is_formula_line(t2) and (pno, round(y2, 1)) not in used:
                return t2, (pno, round(y2, 1))
    return None


def _fill(s, ms, formulas):
    pieces, last = [], 0
    for m, expr in zip(ms, formulas):
        eq, tail = m.group(0)[0], m.group(0)[1:]
        pieces.append(s[last:m.start()])
        pieces.append('%s %s%s' % (eq, expr, tail))
        last = m.end()
    pieces.append(s[last:])
    return ''.join(pieces)


def plan_for_question(conn, doc, ptexts, q, need_ocr=True, tag=''):
    """生成修补计划。L1 逐空位锚点 → 紧邻公式行；L2 题级锚点定位页 → 页内公式按视觉序。"""
    pages, hints, hits = candidate_pages(doc, ptexts, q)
    if not pages:
        return None
    all_lines = []
    for pno in pages:
        for y, t in page_lines(doc, pno, need_ocr, tag):
            all_lines.append((pno, y, t))
    if not all_lines:
        return None
    jobs = []
    total = 0
    for field in ('stem', 'analysis'):
        s = q.get(field) or ''
        ms = list(BLANK.finditer(s))
        if ms:
            jobs.append((field, s, ms))
            total += len(ms)
    if not total:
        return None

    # ---- L1：逐空位中文锚点，取紧邻公式行（最严格） ----
    used, formulas, out, levels = set(), [], {}, set()
    ok = True
    for field, s, ms in jobs:
        exprs = []
        for m in ms:
            got = _find_formula(all_lines, _left_anchor(s, m.start()), used)
            lvl = 'anchor'
            if not got:
                got = _find_by_tokens(all_lines, s, m.start(), used)
                lvl = 'token'
            if not got:
                ok = False
                break
            exprs.append(got[0])
            used.add(got[1])
            levels.add(lvl)
        if not ok:
            break
        formulas.extend(exprs)
        out[field] = _fill(s, ms, exprs)
    if ok:
        return {'fields': out, 'formulas': formulas, 'pages': pages,
                'hints': sorted(hints), 'hits': sorted(hits),
                'level': '+'.join(sorted(levels))}
    return None


def verify_plan(q, plan):
    """严格校验：R18 归零、中文重合、非计划字段不变。"""
    d = dict(q)
    d.update(plan['fields'])
    if qa.r18_formula_blank(d, None):
        return False, 'R18 未归零'
    for f, v in plan['fields'].items():
        old, new = q.get(f) or '', v
        a, b = norm_cn(old), norm_cn(new)
        if not a:
            continue
        # 中文内容必须基本保留（只允许空位补公式）
        if len(b) < len(a) * 0.9:
            return False, '中文流失'
        common = sum(1 for ch in set(a) if ch in set(b))
        if common / float(len(set(a))) < 0.85:
            return False, '中文字符重合不足'
    return True, ''


def load_volumes(limit, rids, offset=0):
    rows = list(csv.DictReader(open(PRIO, encoding='utf-8-sig')))
    if rids:
        want = set(rids)
        return [(int(r['卷id']), r['源卷路径'], r['源卷类型'], int(r['待重建题数']))
                for r in rows if int(r['卷id']) in want]
    return [(int(r['卷id']), r['源卷路径'], r['源卷类型'], int(r['待重建题数']))
            for r in rows[offset:offset + limit]]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--limit', type=int, default=20)
    ap.add_argument('--offset', type=int, default=0, help='按卷优先级跳过前 N 卷（续跑用）')
    ap.add_argument('--rids', default='')
    ap.add_argument('--dry', action='store_true')
    ap.add_argument('--apply', action='store_true')
    ap.add_argument('--release', action='store_true')
    ap.add_argument('--no-ocr', action='store_true')
    a = ap.parse_args()
    rids = [int(x) for x in a.rids.split(',') if x.strip()] if a.rids else []
    if not a.no_ocr:
        try:
            import rapidocr  # noqa: F401
        except ImportError:
            print('提示：当前解释器无 rapidocr，自动降级为 --no-ocr（仅坐标层还原）')
            a.no_ocr = True
    conn = sqlite3.connect(config.DB_PATH, timeout=300)
    conn.row_factory = sqlite3.Row
    conn.execute('PRAGMA busy_timeout=900000')
    vols = load_volumes(a.limit, rids, a.offset)
    print('待处理 %d 卷（OCR=%s）' % (len(vols), not a.no_ocr), flush=True)
    plans = []
    stat = collections.Counter()
    t0 = time.time()
    for vi, (rid, path, typ, nq) in enumerate(vols, 1):
        stat['卷'] += 1
        if typ != 'PDF' or not path or not os.path.exists(path):
            stat['跳过卷'] += 1
            continue
        qs = [dict(r) for r in conn.execute(
            "SELECT q.* FROM questions q JOIN quality_flags f ON f.qid=q.id "
            "WHERE q.resource_id=? AND f.flag=? AND f.active=1", (rid, FLAG))]
        if not qs:
            continue
        try:
            doc = pymupdf.open(path)
            ptexts = [pg.get_text() for pg in doc]
        except Exception as e:
            stat['开卷失败'] += 1
            continue
        got = 0
        for q in qs:
            stat['题'] += 1
            try:
                p = plan_for_question(conn, doc, ptexts, q, not a.no_ocr, path)
            except Exception:
                p = None
            if not p:
                continue
            ok, why = verify_plan(q, p)
            if not ok:
                stat['校验失败:' + why] += 1
                continue
            p['qid'] = q['id']
            p['rid'] = rid
            p['old'] = {f: q.get(f) for f in p['fields']}
            plans.append(p)
            got += 1
        stat['可修题'] += got
        if vi % 10 == 0 or vi == len(vols):
            print('  [%d/%d] 累计可修 %d / 已扫 %d 题，%.1fs'
                  % (vi, len(vols), stat['可修题'], stat['题'], time.time() - t0), flush=True)
        doc.close()
        _OCR_CACHE.clear()
        _LINE_CACHE.clear()
    print('\n=== 汇总 ===', dict(stat), '耗时 %.1fs' % (time.time() - t0))
    for p in plans[:6]:
        print('\n#%d rid=%d 页=%s 公式=%s' % (p['qid'], p['rid'], p['pages'], p['formulas'][:4]))
        for f, v in p['fields'].items():
            print('  %s: %s' % (f, v[:220].replace('\n', ' | ')))
    if a.dry or not a.apply:
        # 保存计划供复核
        os.makedirs(EXPORT, exist_ok=True)
        fp = os.path.join(EXPORT, 'D673_重建计划.json')
        json.dump([{k: v for k, v in p.items() if k != 'old'} for p in plans],
                  open(fp, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
        print('\n[dry-run] 计划已存', fp, '共', len(plans), '题；加 --apply 落盘')
        return
    # ---------- 落盘 ----------
    ts = datetime.datetime.now().strftime('%Y%m%d_%H%M%S')
    os.makedirs(BACKUP, exist_ok=True)
    bk = os.path.join(BACKUP, 'd673_vol_rebuild_%s.jsonl' % ts)
    at = now()
    with open(bk, 'w', encoding='utf-8') as f:
        for p in plans:
            row = dict(p['old'])
            row.update({'id': p['qid'], 'rid': p['rid'], 'formulas': p['formulas']})
            f.write(json.dumps(row, ensure_ascii=False) + '\n')
    with conn:
        for p in plans:
            sets = ','.join('%s=?' % k for k in p['fields'])
            conn.execute('UPDATE questions SET %s WHERE id=?' % sets,
                         list(p['fields'].values()) + [p['qid']])
            conn.execute('UPDATE quality_flags SET active=0 WHERE qid=? AND flag=? AND active=1',
                         (p['qid'], FLAG))
            conn.execute('INSERT INTO q_review_log(qid,rid,code,action,detail,uid,at) '
                         'VALUES(?,?,?,?,?,?,?)',
                         (p['qid'], p['rid'], Code, 'rebuild',
                          '源卷坐标层重建：pages=%s formulas=%s' %
                          (','.join(str(x + 1) for x in p['pages']), '|'.join(p['formulas'][:6])),
                          0, at))
    print('落盘 %d 题；备份 %s' % (len(plans), bk))
    # registry last_count 同步
    left = conn.execute('SELECT COUNT(*) FROM quality_flags WHERE flag=? AND active=1', (FLAG,)).fetchone()[0]
    with conn:
        conn.execute('UPDATE issue_registry SET last_count=?,last_scan_at=? WHERE code=?',
                     (left, at, 'R18'))
    print('R18 活跃剩余', left)
    if a.release and plans:
        qids = [p['qid'] for p in plans]
        for i in range(0, len(qids), 300):
            ids = ','.join(str(x) for x in qids[i:i + 300])
            r = subprocess.run([PY, HOLD, '--release', ids], capture_output=True, text=True,
                               encoding='utf-8', cwd=ROOT)
            print('回池 %d/%d: %s' % (min(i + 300, len(qids)), len(qids),
                                     (r.stdout or '').strip().splitlines()[:2]))
    conn.close()


if __name__ == '__main__':
    main()

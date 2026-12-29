# -*- coding: utf-8 -*-
"""整卷按位置重建：题数与库里对齐的卷，按 seq 逐题比对，只换库里脏的题（保留 qid）。

用法：python tools\rescue_paper.py 9346            # 预演
      python tools\rescue_paper.py 9346 --go       # 写库（备份）
"""
import os, sys, re, json, sqlite3, datetime, difflib

ROOT = r'E:\jin\netclass'
sys.path.insert(0, ROOT)
os.chdir(ROOT)
sys.stdout.reconfigure(encoding='utf-8')
import parser, review_kit
from tools.rescue_batch import is_stem_pile, dirty_opt

DB = os.path.join(ROOT, 'data', 'app.db')
TODAY = datetime.date.today().strftime('%Y%m%d')


def stem_parts(stem):
    u"""把题干里 A. xxx B. yyy C. zzz D. www 切成四段文字"""
    ms = list(re.finditer(u'(?<![A-Za-z])[ABCD]\\s*[.．]', stem or ''))
    if len(ms) < 2:
        return []
    out = []
    for i, m in enumerate(ms[:4]):
        end = ms[i + 1].start() if i + 1 < len(ms) else len(stem)
        seg = (stem[m.end():end] or '').strip()
        out.append(seg[:40])
    return out


def main():
    rid = int(sys.argv[1])
    go = '--go' in sys.argv
    c = sqlite3.connect(DB, timeout=90)
    c.row_factory = sqlite3.Row
    rr = dict(c.execute('SELECT * FROM resources WHERE id=?', (rid,)).fetchone())
    qs = [dict(x) for x in c.execute('SELECT id,seq,stem,options,answer,analysis,qtype FROM questions '
                                     'WHERE resource_id=? ORDER BY seq,id', (rid,))]
    pdf = review_kit.to_pdf(rid)
    if not pdf:
        print('没有原卷 PDF'); return
    try:
        import pymupdf
    except Exception:
        import fitz as pymupdf
    doc = pymupdf.open(pdf)
    try:
        lines = []
        for p in range(doc.page_count):
            lines.extend(doc[p].get_text().split('\n'))
    finally:
        doc.close()
    got = parser.parse_lines(lines, keep_num=True, subject=rr.get('subject') or '')
    print('卷 %s | 库里 %d 题，重解 %d 题' % (rid, len(qs), len(got)))
    # 题数常差 1-3（卷首/卷末多切或少切一题），别直接放弃：先找最优错位偏移
    def align_score(off):
        pairs = 0
        sc = 0.0
        for i, q in enumerate(qs):
            j = i + off
            if j < 0 or j >= len(got):
                continue
            g = got[j]
            a = difflib.SequenceMatcher(None, (q['stem'] or '')[:60], (g.get('stem') or '')[:60]).ratio()
            b = difflib.SequenceMatcher(None, q['options'] or '', json.dumps(g.get('options') or [], ensure_ascii=False)).ratio()
            sc += a + b
            pairs += 1
        return (sc / pairs) if pairs else -1

    best_off, best_sc = 0, -9
    for off in range(-3, 4):
        if not (0 <= 0 + off < len(got)):
            continue
        s = align_score(off)
        if s > best_sc:
            best_off, best_sc = off, s
    print('最优错位 %+d，平均相似度 %.3f' % (best_off, best_sc))
    if best_sc < 0.3:
        print('对不齐（%.3f），放弃。请走单题重解。' % best_sc)
        return
    # 卷内真重复：同卷内去掉空格后前 40 字完全相同的题，只留 seq 最小的那条
    dup_ids = set()
    grp = {}
    for q in c.execute("SELECT id,seq,substr(replace(coalesce(stem,''),' ',''),1,40) s FROM questions "
                       "WHERE resource_id=? ORDER BY seq,id", (rid,)):
        grp.setdefault(q[2], []).append(q[0])
    for s, ids in grp.items():
        if len(ids) > 1:
            dup_ids.update(ids[1:])
    out, n_ok, n_skip, n_dup = [], 0, 0, 0
    plan = []
    last_j = -10
    prev_idx = -1
    for i, q in enumerate(qs):
        if q['id'] in dup_ids:
            n_dup += 1
            out.append([q['id'], q['seq'], '重复', (q['stem'] or '')[:40], '同卷已有同题，先留着，待去重'])
            continue
        hint = i + best_off
        parts = stem_parts(q['stem'] or '')
        # 逐题认领（必须单调递增，防止两题认领到同一处——那多半是库内重复题）
        # 先在本题附近 ±5 找；附近全被前面的题占掉了（多切/少切导致整体前移），就放开到全卷
        cand = [j for j in range(len(got)) if abs(j - hint) <= 5]
        if not cand:
            cand = list(range(max(0, hint - 10), min(len(got), hint + 11)))
        near = cand
        best = None
        for j in near:
            g = got[j]
            gopts = [str(x or '').strip() for x in (g.get('options') or [])]
            if parts and len(gopts) >= 2:
                sc = sum(difflib.SequenceMatcher(None, parts[k], gopts[k]).ratio()
                         for k in range(min(len(parts), 4))) / 4.0
            else:
                sc = difflib.SequenceMatcher(None, (q['stem'] or '')[:60],
                                             (g.get('stem') or '')[:60]).ratio()
            if not best or sc > best[0]:
                best = (sc, j, g)
        if not best:
            n_skip += 1
            out.append([q['id'], q['seq'], '跳过', (q['stem'] or '')[:40], '窗口里没有题'])
            continue
        asc, j, g = best
        if j == prev_idx:
            n_dup += 1
            out.append([q['id'], q['seq'], '重复(idx%d)' % j, (q['stem'] or '')[:40], '与上一条认领到同一题，是卷内重复'])
            continue
        prev_idx = j
        cur_o = json.loads(q['options'] or '[]') if q['options'] else []
        if not isinstance(cur_o, list):
            cur_o = []
        new_stem = (g.get('stem') or '').strip()
        new_o = [str(x or '').strip() for x in (g.get('options') or [])]
        cur_dirty = (is_stem_pile(q['stem']) or bool(re.match(u'^\\s*[A-F][.．]', q['stem'] or ''))
                     or any(dirty_opt(o, q['stem'] or '') for o in cur_o))
        new_clean = bool(new_stem) and not is_stem_pile(new_stem) and not any(dirty_opt(o, new_stem) for o in new_o)
        if cur_dirty and new_clean and asc >= 0.45:
            n_ok += 1
            last_j = j
            plan.append((q['id'], new_stem, (new_o + ['', '', '', ''])[:4], q['seq']))
            out.append([q['id'], q['seq'], '换(idx%d)' % j, new_stem[:52], json.dumps(new_o, ensure_ascii=False)[:88]])
        else:
            n_skip += 1
            out.append([q['id'], q['seq'], '跳过', (q['stem'] or '')[:40],
                        '库里脏=%s 新值干净=%s 认领=%.2f' % (cur_dirty, new_clean, asc)])
    for r in out:
        print('  %-8s seq=%-3s %-10s | %-46s | %s' % (
            r[0], r[1], r[2], (r[3] or '').replace('\n', ' ')[:46],
            (r[4] if len(r) > 4 else '').replace('\n', ' ')))
    print('要换 %d 题，重复 %d 题，跳过 %d 题' % (n_ok, n_dup, n_skip))
    if not go or not plan:
        return
    bak = '_paper_bak_%s' % TODAY
    c.execute('CREATE TABLE IF NOT EXISTS %s AS SELECT * FROM questions WHERE 0' % bak)
    for qid, stem, opts, seq in plan:
        c.execute('INSERT INTO %s SELECT * FROM questions WHERE id=?' % bak, (qid,))
        c.execute('UPDATE questions SET stem=?,options=? WHERE id=?',
                  (stem, json.dumps(opts, ensure_ascii=False), qid))
        c.execute("UPDATE quality_flags SET active=0 WHERE qid=? AND flag LIKE 'issue_r%'", (qid,))
        c.execute("INSERT INTO q_review_log(qid,rid,code,action,detail,uid,at) VALUES(?,?,?,?,?,?,datetime('now'))",
                  (qid, rid, 'PAPER', 'rebuild', json.dumps({'seq': seq}, ensure_ascii=False), 2))
    c.commit()
    print('已写库 %d 题，备份 %s' % (len(plan), bak))


if __name__ == '__main__':
    main()

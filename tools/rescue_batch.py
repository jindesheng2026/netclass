# -*- coding: utf-8 -*-
"""批量定点重建：把"题干是选项堆"的题，按原卷重解 + 保守合并，先预演出名单。

用法：
  python tools\rescue_batch.py                 # 预演，只出 CSV
  python tools\rescue_batch.py --go            # 按预演结论真写库（备份 + 保留 qid）
  python tools\rescue_batch.py --limit 50      # 只跑前 50 条
筛选：在池的选择/多选题，题干以 A. 开头且前 80 字里出现 ≥2 个选项标签（选项堆）。
"""
import os, sys, re, json, csv, sqlite3, datetime, difflib

ROOT = r'E:\jin\netclass'
sys.path.insert(0, ROOT)
os.chdir(ROOT)
sys.stdout.reconfigure(encoding='utf-8')
import parser, review_kit

DB = os.path.join(ROOT, 'data', 'app.db')
TAG = 'RESCUE'
TODAY = datetime.date.today().strftime('%Y%m%d')
OUT = os.path.join(ROOT, 'data', 'export', 'RESCUE_定点重建预演_%s.csv' % TODAY)

LBL = re.compile(u'(?<![A-Za-z])[ABCDEF][.．、]')


def is_stem_pile(stem):
    """题干整个就是 A./B./C./D. 四段选项——不是"A、B 是两个人"那种叙述题。
    要求：开头第一个标签是 A；前 80 字里 A,B,C,D 各出现一次且按序；相邻标签间隔 >=6 字
    （"A、B、C、D 四人一起"这种列举间距只有 1-2 字，要排除）；D 后面还有选项内容。
    """
    s = (stem or '').lstrip()
    head = s[:110]
    ms = list(LBL.finditer(head))
    if not ms:
        return False
    if head[ms[0].start()] != 'A':
        return False
    seq = []
    for m in ms:
        ch = head[m.start()]
        if ch in [x for x, _ in seq]:
            continue
        seq.append((ch, m.start()))
        if len(seq) == 4:
            break
    if len(seq) < 4 or ''.join(x for x, _ in seq) != 'ABCD':
        return False
    gaps = [seq[i + 1][1] - seq[i][1] for i in range(3)]
    if min(gaps) < 6:      # 列举型：A、B、C、D 紧挨着
        return False
    return len(s) - seq[3][1] >= 4


def dirty_opt(o, stem):
    """选项是否像被上一题/题干污染：空括号、超长、吞了题干词、或和题干有长重合。"""
    o = (o or '').strip()
    if not o:
        return False
    if re.search(u'（\\s*）|\\(\\s*\\)', o):
        return True
    if len(o) > 40:
        return True
    if len(o) > 34 and re.search(u'？|下列|如图|图中|说法|判断|实验|叙述', o):
        return True
    m = difflib.SequenceMatcher(None, o, stem or '').find_longest_match(0, len(o), 0, len(stem or ''))
    return m.size >= 5


def merge(cur_stem, cur_opts, new_stem, new_opts):
    """保守合并：只救残缺、不改字。返回 (stem, opts, 变更字段, 说明)"""
    changed, note = [], []
    stem = new_stem
    cs = (cur_stem or '').strip()
    stem_bad = bool(re.match(u'^\\s*[A-F][.．、]', cs)) or \
        (len(LBL.findall(cs[:120])) >= 2 and len(cs) < 160)
    if cs and not stem_bad and len(new_stem) < len(cs) + 6:
        stem = cs
    if stem != (cur_stem or '').strip():
        changed.append('题干')
    merged, used, kept = [], [], []
    for i in range(4):
        n = (new_opts[i] if i < len(new_opts) else '') or ''
        n = str(n).strip()
        c = str(cur_opts[i] or '').strip() if i < len(cur_opts) else ''
        if not c:
            pick, tag = (n, 'new' if n else '')
        elif not n:
            pick, tag = c, 'keep'
        elif len(n) >= len(c) + 6 and len(n) >= len(c) * 1.4:
            pick, tag = n, 'new'
        elif re.search(u'[A-F][.．、]', c) and len(c) < 40:
            pick, tag = n, 'new'
        elif n and c.startswith(n) and re.search(u'如图|所示|下列|（）|\\(\\)|图中|题图|故选|【答', c[len(n):]):
            pick, tag = n, 'new'
        else:
            pick, tag = c, 'keep'
        merged.append(pick)
        (used if tag == 'new' else kept).append('ABCD'[i])
    if merged != [str(x or '').strip() for x in cur_opts[:4]].__add__([''] * (4 - len(cur_opts[:4]))):
        changed.append('选项')
    if kept:
        note.append('选项' + '/'.join(kept) + '留存')
    if used:
        note.append('选项' + '/'.join(used) + '替换')
    return stem, merged, changed, '；'.join(note)


def main():
    go = '--go' in sys.argv
    limit = 10 ** 9
    for i, a in enumerate(sys.argv):
        if a == '--limit':
            limit = int(sys.argv[i + 1])
    c = sqlite3.connect(DB, timeout=90)
    c.row_factory = sqlite3.Row
    rows = c.execute("SELECT id,resource_id,seq,qtype,stem,options,answer,analysis FROM questions "
                     "WHERE pickable=1 AND qtype IN ('choice','multi') AND ("
                     "stem GLOB 'A.*' OR stem GLOB 'A．*' OR stem GLOB 'A、*' OR stem GLOB 'A, *')").fetchall()
    cand = [dict(r) for r in rows if is_stem_pile(r['stem'])]
    print('候选（题干选项堆）:%d 条' % len(cand))
    names = {r['id']: r['name'] for r in c.execute('SELECT id,name FROM resources')}
    subj = {r['id']: r['subject'] for r in c.execute('SELECT id,subject FROM resources')}

    out, ok_cnt, skip = [], 0, 0
    seen_new = {}
    try:
        import pymupdf
    except Exception:
        import fitz as pymupdf
    by_rid = {}
    for q in cand[:limit]:
        by_rid.setdefault(q['resource_id'], []).append(q)

    for rid, qs in by_rid.items():
        pdf = review_kit.to_pdf(rid)
        if not pdf:
            for q in qs:
                out.append([q['id'], rid, names.get(rid, ''), '', '跳过：没有原卷 PDF'])
            skip += len(qs)
            continue
        doc = pymupdf.open(pdf)
        cache = {}

        def ptext(p):
            if p not in cache:
                cache[p] = doc[p - 1].get_text() if p <= doc.page_count else ''
            return cache[p]

        try:
            for q in qs:
                try:
                    loc = review_kit.locate(q)
                    pages = [p for p in (loc.get('pages') or []) if p]
                    if not pages:
                        out.append([q['id'], rid, names.get(rid, ''), '', '跳过：页码没定位到'])
                        skip += 1
                        continue
                    txt = '\n'.join(ptext(p) for p in pages)
                    got = parser.parse_lines(txt.split('\n'), keep_num=True, subject=subj.get(rid) or '')
                    if not got:
                        out.append([q['id'], rid, names.get(rid, ''), '', '跳过：这页重解不出题'])
                        skip += 1
                        continue
                    base, oldo = q['stem'] or '', q['options'] or ''
                    best = None
                    for g in got:
                        s = difflib.SequenceMatcher(None, base[:70], (g.get('stem') or '')[:70]).ratio()
                        o = difflib.SequenceMatcher(None, oldo, json.dumps(g.get('options') or [], ensure_ascii=False)).ratio()
                        sc = s + 1.2 * o
                        if not best or sc > best[0]:
                            best = (sc, g)
                    sc, g = best
                    if sc < 0.55:
                        out.append([q['id'], rid, names.get(rid, ''), round(sc, 2), '跳过：重解对不上'])
                        skip += 1
                        continue
                    try:
                        cur_o = json.loads(oldo or '[]')
                        if not isinstance(cur_o, list):
                            cur_o = []
                    except Exception:
                        cur_o = []
                    # 新值自身体检（只看重解出来的那份，脏就直接放弃）
                    new_stem = (g.get('stem') or '').strip()
                    new_o = [str(x or '').strip() for x in (g.get('options') or [])]
                    bad = []
                    head = new_stem.lstrip()[:120]
                    lbls = LBL.findall(head)
                    if (head and LBL.match(head) and len(lbls) >= 3) or len(new_stem) < 10:
                        bad.append('新题干仍是选项堆/太短')
                    if any(re.search(u'[ⅣⅤⅥⅦⅧⅨⅩ]|第[一二三四五六]大题|（\\d+分）|【IMG', o) for o in new_o):
                        bad.append('新选项吞了下一节/图片标记')
                    if bad:
                        out.append([q['id'], rid, names.get(rid, ''), round(sc, 2), '跳过：' + '；'.join(bad)])
                        skip += 1
                        continue
                    cur_stem = (q['stem'] or '').strip()
                    cur_dirty = is_stem_pile(cur_stem) or any(dirty_opt(o, cur_stem) for o in cur_o)
                    new_clean = (not any(dirty_opt(o, new_stem) for o in new_o)) and not is_stem_pile(new_stem)
                    if cur_dirty and new_clean:
                        # 库里整题是旧解析的坏数据，重解结果是干净的 → 整组替换，别逐项保
                        stem, opts = new_stem, (new_o + ['', '', '', ''])[:4]
                        changed, note = ['题干', '选项'], '库里是旧坏数据，整组换成重解结果'
                    else:
                        stem, opts, changed, note = merge(q['stem'], cur_o, new_stem, new_o)
                    dirty = [o for o in opts if dirty_opt(o, stem)]
                    if dirty:
                        out.append([q['id'], rid, names.get(rid, ''), round(sc, 2),
                                    '跳过：合并后仍脏（%s…）' % dirty[0][:26]])
                        skip += 1
                        continue
                    if not changed:
                        out.append([q['id'], rid, names.get(rid, ''), round(sc, 2), '跳过：重解与库里一致'])
                        skip += 1
                        continue
                    # 同卷撞车去重：两道题认领到同一个重解题 → 只留 seq 小的那道
                    k = (rid, stem[:60])
                    if k in seen_new and seen_new[k] != q['id']:
                        out.append([q['id'], rid, names.get(rid, ''), round(sc, 2),
                                    '跳过：与 #%s 认领到同一题' % seen_new[k]])
                        skip += 1
                        continue
                    seen_new[k] = q['id']
                    ok_cnt += 1
                    out.append([q['id'], rid, names.get(rid, ''), round(sc, 2),
                                '可救：' + '、'.join(changed) + ('（' + note + '）' if note else ''),
                                stem[:90], json.dumps(opts, ensure_ascii=False)[:120]])
                    q['_new'] = (stem, opts)
                except Exception as e:
                    out.append([q['id'], rid, names.get(rid, ''), '', '跳过：异常 %s' % str(e)[:40]])
                    skip += 1
        finally:
            doc.close()

    hdr = ['qid', 'rid', '卷名', '相似度', '结论', '新题干(截断)', '新选项(截断)']
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, 'w', encoding='utf-8-sig', newline='') as f:
        w = csv.writer(f)
        w.writerow(hdr)
        w.writerows(out)
    print('可救 %d 条，跳过 %d 条 → %s' % (ok_cnt, skip, OUT))

    if not go:
        print('（预演，未写库。确认后加 --go）')
        return

    bak = '_rescue_bak_%s' % TODAY
    c.execute('DROP TABLE IF EXISTS %s' % bak)
    c.execute('CREATE TABLE %s AS SELECT * FROM questions WHERE 0' % bak)
    n_write = 0
    for rid, qs in by_rid.items():
        for q in qs:
            if '_new' not in q:
                continue
            stem, opts = q['_new']
            c.execute('INSERT INTO %s SELECT * FROM questions WHERE id=?' % bak, (q['id'],))
            c.execute('UPDATE questions SET stem=?, options=? WHERE id=?',
                      (stem, json.dumps(opts, ensure_ascii=False), q['id']))
            c.execute("UPDATE quality_flags SET active=0 WHERE qid=? AND flag LIKE 'issue_r%'", (q['id'],))
            c.execute("INSERT INTO q_review_log(qid,rid,code,action,detail,at) VALUES(?,?,?,?,?,datetime('now'))",
                      (q['id'], rid, TAG, 'rescue', json.dumps({'opts': opts}, ensure_ascii=False)))
            n_write += 1
    c.commit()
    print('已写库 %d 条，备份表 %s' % (n_write, bak))


if __name__ == '__main__':
    main()

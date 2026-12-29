# -*- coding: utf-8 -*-
"""修「答案文件在库、但学生版解析出 0 答案」的卷：解析答案文件，按卷面题号回填。

默认 dry-run，只出明细不写库。--apply 才写库（写前自动备份）。
用法：
  python tools/repair_noans.py --limit 20
  python tools/repair_noans.py                 # 全量 dry-run
  python tools/repair_noans.py --apply
  python tools/repair_noans.py --apply --only 5258,7760
"""
import os
import re
import sys
import csv
import time

ROOT = r'E:\jin\netclass'
sys.path.insert(0, ROOT)
os.chdir(ROOT)

import db
import parser
import textkit
import ansfile

CSV_IN = os.path.join(ROOT, 'data', 'export', '答案文件待补_清单.csv')
CSV_OUT = os.path.join(ROOT, 'data', 'export', '答案回填_明细.csv')
CSV_SAMPLE = os.path.join(ROOT, 'data', 'export', '答案回填_抽样对照.csv')
TMP = os.path.join(ROOT, 'data', '_tmp_ans')


def load_targets():
    rows = list(csv.DictReader(open(CSV_IN, encoding='utf-8-sig')))
    return [r for r in rows if r['状态'] == 'IN_LIB_NOANS']


def norm_stem(s):
    return re.sub(r'\s+|【(?:IMG|FIG):[^】]*】', '', s or '')[:40]


def body_questions(path, rid):
    media = os.path.join(TMP, 'b%d' % rid)
    os.makedirs(media, exist_ok=True)
    lines, _imgs = textkit.extract_text_lines(path, media, 'b%d' % rid)
    if sum(len(x) for x in lines) < 60:
        return None
    qs = parser.try_multi_set(lines, subject='', unit_hint='')
    if qs is None:
        qs = parser.parse_lines(lines, keep_num=True)
    return qs


def answer_text(path, rid):
    media = os.path.join(TMP, 'a%d' % rid)
    os.makedirs(media, exist_ok=True)
    lines, _imgs = textkit.extract_text_lines(path, media, 'a%d' % rid)
    return lines


def fix_nums(qs):
    """把「正文 1..30 后又重开 1,2,3」的材料小问顺延成 31,32,33。
    只有能完整解释成「连续段 + 重开号」才返回，否则 None（不乱猜）。"""
    out = []
    seg_start = 0
    expect = 1
    for q in qs:
        n = q.get('_num')
        if not isinstance(n, int) or n < 1:
            return None
        if n != expect:
            if n == 1 and out:
                seg_start = out[-1]
            else:
                return None
        out.append(seg_start + n)
        expect = n + 1
    return out


def align_by_stem(qs, ans_qs):
    """解析版答案文件（含完整题干）：按题干相似度对齐，绕开题号错乱。
    只有唯一最高且≥0.75 才采用。"""
    import difflib
    cands = [(re.sub(r'\s+', '', q['stem'])[:120], q['answer'])
             for q in ans_qs if q.get('answer') and len(re.sub(r'\s+', '', q['stem'])) >= 12]
    if len(cands) < 3:
        return {}
    out = {}
    for q in qs:
        s = re.sub(r'\s+', '', q['stem'])[:120]
        if len(s) < 10:
            continue
        best, best_r, second = None, 0.0, 0.0
        for t, a in cands:
            r = difflib.SequenceMatcher(None, s, t).quick_ratio()
            if r < 0.6:
                continue
            r = difflib.SequenceMatcher(None, s, t).ratio()
            if r > best_r:
                best, second, best_r = a, best_r, r
            elif r > second:
                second = r
        if best and best_r >= 0.75 and best_r - second >= 0.1:
            out[q['seq']] = best
    return out


def main():
    args = sys.argv[1:]
    apply_ = '--apply' in args
    only = None
    limit = None
    for i, a in enumerate(args):
        if a == '--only' and i + 1 < len(args):
            only = {int(x) for x in args[i + 1].split(',') if x.strip().isdigit()}
        if a == '--limit' and i + 1 < len(args):
            limit = int(args[i + 1])

    targets = load_targets()
    if only:
        targets = [t for t in targets if int(t['目标卷id']) in only]
    if limit:
        targets = targets[:limit]

    rows, samples = [], []
    st = {'卷': 0, '写入': 0, '跳过': 0, '补答案数': 0}
    t0 = time.time()
    for t in targets:
        rid = int(t['目标卷id'])
        st['卷'] += 1
        r = db.q1('SELECT id,path,name,subject,grade,parse_status,question_count,answer_count FROM resources WHERE id=?', (rid,))
        rec = {'目标卷id': rid, '卷名': (r['name'] if r else t['目标卷名'])[:60], '学科': t['学科'],
               '题数': 0, '补答案': 0, '覆盖率': '', '状态': '', '备注': ''}
        if not r:
            rec.update(状态='SKIP', 备注='库内无此资源'); rows.append(rec); st['跳过'] += 1; continue
        if (r['answer_count'] or 0) > 0:
            rec.update(状态='SKIP', 备注='已有答案%d' % r['answer_count']); rows.append(rec); st['跳过'] += 1; continue

        d = os.path.dirname(r['path'])
        ans_path = os.path.join(d, t['答案文件名'])
        if not os.path.exists(ans_path):
            rec.update(状态='SKIP', 备注='答案文件不在磁盘'); rows.append(rec); st['跳过'] += 1; continue

        try:
            qs = body_questions(r['path'], rid)
        except Exception as e:
            rec.update(状态='SKIP', 备注='学生版解析异常:%s' % str(e)[:40]); rows.append(rec); st['跳过'] += 1; continue
        if not qs:
            rec.update(状态='SKIP', 备注='学生版无文本'); rows.append(rec); st['跳过'] += 1; continue
        rec['题数'] = len(qs)

        db_q = db.qall('SELECT seq,qtype,stem,answer FROM questions WHERE resource_id=? ORDER BY seq', (rid,))
        if len(db_q) != len(qs):
            rec.update(状态='SKIP', 备注='题数不一致 库%d/重解%d' % (len(db_q), len(qs)))
            rows.append(rec); st['跳过'] += 1; continue
        same = sum(1 for a, b in zip(db_q, qs)
                   if norm_stem(a['stem'])[:20] == norm_stem(b['stem'])[:20])
        if same < len(qs) * 0.9:
            rec.update(状态='SKIP', 备注='题干对不齐 %d/%d' % (same, len(qs)))
            rows.append(rec); st['跳过'] += 1; continue

        # 题号：能解释成连续段就顺延修正；解释不了也不拦，走题干对齐兜底
        nums = fix_nums(qs)
        if nums:
            for q, n in zip(qs, nums):
                q['_num'] = n

        amap = {}
        try:
            alines = answer_text(ans_path, rid)
            amap, _how = ansfile.parse_answer_text(alines)
        except Exception:
            pass

        def is_obj(q):
            if q['qtype'] in ('choice', 'multi', 'judge'):
                return True
            return len(q.get('options') or []) >= 2

        n_obj = sum(1 for q in qs if is_obj(q))

        def build(getter, tag):
            got, bad = [], 0
            for q in qs:
                v = getter(q)
                if not v or not is_obj(q):
                    continue
                head = norm_stem(v)[:20]
                stem_head = norm_stem(q['stem'])[:20]
                if head and stem_head and (head == stem_head or head in stem_head or stem_head in head):
                    bad += 1
                    continue
                if re.search(r'下列|如图|正确的是|不正确的是|（\s*）|\(\s*\)', v):
                    bad += 1
                    continue
                if q['qtype'] == 'judge':
                    if not re.search(r'正确|错误|对|错|√|×|✓|✗', v) or len(v) > 14:
                        continue
                elif q['qtype'] == 'solve':
                    continue          # 解答题即使带选项也不补（解析畸形居多）
                elif not re.fullmatch(r'[A-E]', v):
                    continue          # 只认单字母：连排答案被粘成 AB/BD 的一律不要
                got.append((q['seq'], q.get('_num'), q['qtype'], q['stem'][:80], v[:200], tag))
            return got, bad

        fill, dirty = build(lambda q: amap.get(q['_num']) if nums else None, '题号')
        # 题号路径不够：把答案版当解析卷重解析，用题干相似度对齐（绕开题号错乱）
        if n_obj and len(fill) / float(n_obj) < 0.9:
            try:
                ans_qs = body_questions(ans_path, rid)
            except Exception:
                ans_qs = None
            if ans_qs:
                bmap = align_by_stem(qs, ans_qs)
                fill_b, dirty_b = build(lambda q: bmap.get(q['seq']), '题干')
                if len(fill_b) > len(fill):
                    fill, dirty = fill_b, dirty_b

        cov = len(fill) / float(n_obj) if n_obj else 0
        rec['补答案'] = len(fill)
        rec['覆盖率'] = '%.0f%%' % (cov * 100)
        # 答案分布合理性：单一字母占比过高说明整体错位，宁可整卷不写
        letters = [f[4] for f in fill if re.fullmatch(r'[A-E]', f[4])]
        if len(letters) >= 8:
            top = max(letters.count(c) for c in set(letters))
            if top / float(len(letters)) > 0.6:
                rec.update(状态='SKIP', 备注='答案分布异常（%s 占 %d/%d）' % (
                    max(set(letters), key=letters.count), top, len(letters)))
                rows.append(rec); st['跳过'] += 1; continue
        if dirty and dirty >= max(2, len(qs) * 0.2):
            rec.update(状态='SKIP', 备注='答案污染 %d 条（题干被当答案）' % dirty)
            rows.append(rec); st['跳过'] += 1; continue
        # 门槛：客观题≥3 道且客观题覆盖≥80%
        if n_obj < 3 or cov < 0.8 or len(fill) < 3:
            rec.update(状态='SKIP', 备注='客观题覆盖不足 %d/%d' % (len(fill), n_obj))
            rows.append(rec); st['跳过'] += 1; continue

        if apply_:
            with db.db() as conn:
                for seq, _num, _qt, _st, v, _tag in fill:
                    conn.execute('UPDATE questions SET answer=?, has_answer=1, pickable=CASE WHEN pickable=1 THEN 1 ELSE 0 END WHERE resource_id=? AND seq=?',
                                 (v, rid, seq))
                conn.execute("UPDATE resources SET parse_status='parsed', answer_count=?, parse_msg=? WHERE id=?",
                             (len(fill), '答案回填 %d/%d（%s对齐，源：%s）' % (len(fill), len(qs), fill[0][5], os.path.basename(ans_path)), rid))
            rec['状态'] = 'WROTE'
            st['写入'] += 1
            st['补答案数'] += len(fill)
        else:
            rec['状态'] = 'DRY'
            st['补答案数'] += len(fill)
        rec['备注'] = '%s对齐 %d/%d' % (fill[0][5], len(fill), n_obj)
        rows.append(rec)

        for it in fill[:3]:
            samples.append({'目标卷id': rid, '卷名': rec['卷名'], 'seq': it[0], '卷面题号': it[1],
                            '题型': it[2], '题干': it[3], '答案': it[4], '对齐方式': it[5]})

    with open(CSV_OUT, 'w', newline='', encoding='utf-8-sig') as f:
        w = csv.DictWriter(f, fieldnames=['目标卷id', '卷名', '学科', '题数', '补答案', '覆盖率', '状态', '备注'])
        w.writeheader(); w.writerows(rows)
    with open(CSV_SAMPLE, 'w', newline='', encoding='utf-8-sig') as f:
        w = csv.DictWriter(f, fieldnames=['目标卷id', '卷名', 'seq', '卷面题号', '题型', '题干', '答案', '对齐方式'])
        w.writeheader(); w.writerows(samples)
    print(st)
    print('明细 ->', CSV_OUT, '抽样 ->', CSV_SAMPLE, '耗时 %.1fs' % (time.time() - t0))


if __name__ == '__main__':
    main()

# -*- coding: utf-8 -*-
"""七下数学目录：按 §65 批量重解析（不写库）
   卷型 → 配对 → 影子解析 → 题号严格性 → 答案来源 → 原卷对照 → 与库对比 → 三档判定
   本批无独立答案卷；整本教辅(>50MB)跳过；同 hash 文件去重
   用法：python tools/_d7b_run.py [--limit N] [--only 关键字]
"""
import os, re, sys, csv, json, time, sqlite3, zipfile, hashlib
sys.path.insert(0, r'E:\jin\netclass')
sys.stdout.reconfigure(encoding='utf-8')
ROOT = r'D:\资料库\04 待归类\新增初中数学试卷\七下数学'
OUT = r'E:\jin\netclass\data\export'
MEDIA = os.path.join(OUT, '_d7b_media')
os.makedirs(MEDIA, exist_ok=True)

import parser as P
import origcheck as OC
P.MEDIA_DIR = MEDIA

NONPAPER = re.compile(r'知识梳理|知识清单|知识归纳|考点汇总|考点梳理|讲义|学案|教案|答题卡|思维导图')
ANSWER = re.compile(r'答案解析|参考答案|答案|解析版|解析|评分标准|教师')
PAPER_TAG = re.compile(r'原卷版|学生版|试卷版|题目')
PAGES = re.compile(r'[【（(]\s*\d+\s*页\s*[】）)]')


def core_of(name):
    n = PAGES.sub('', name)
    n = re.sub(r'[（(]\s*(答案解析|参考答案|答案|解析版|解析|评分标准|原卷版|学生版|试卷版|题目|教师|学生)\s*[）)]', '', n)
    n = re.sub(r'[（(]\s*北师大版\s*\d{4}\s*[）)]', '', n)
    n = re.sub(r'[-—_ ]*\d+\s*页', '', n)
    return re.sub(r'\s+', '', n).strip('-_ .')


def kind_of(name):
    if NONPAPER.search(name):
        return 'nonpaper'
    if PAPER_TAG.search(name):
        return 'paper'
    if ANSWER.search(name):
        return 'answer'
    return 'paper'


def page_count(path):
    try:
        if path.lower().endswith('.pdf'):
            import fitz
            with fitz.open(path) as d:
                return len(d)
        with zipfile.ZipFile(path) as z:
            for n in ('docProps/app.xml',):
                if n in z.namelist():
                    t = z.read(n).decode('utf-8', 'ignore')
                    m = re.search(r'<Pages>(\d+)</Pages>', t)
                    if m:
                        return int(m.group(1))
    except Exception:
        pass
    return None


def loop_points(qs, gap=5):
    seen, loops = {}, []
    for i, q in enumerate(qs):
        n = q.get('_num')
        if not n:
            continue
        if n in seen:
            if i - seen[n] >= gap:
                loops.append(i)
        else:
            seen[n] = i
    return loops


def strict_of(qs):
    """返回 (ok, why, offsets)"""
    if not qs:
        return False, '无题', []
    nums = [q.get('_num') for q in qs]
    miss = sum(1 for n in nums if not n)
    if miss:
        return False, '题号缺失 %d 条' % miss, []
    dup = [n for n in set(nums) if nums.count(n) > 1]
    if dup:
        return False, '题号重复 %s' % dup[:5], []
    offs = [int(n) - int(q['seq']) for n, q in zip(nums, qs)]
    if len(set(offs)) > 1:
        return False, '偏移不恒定 %s' % sorted(set(offs))[:6], offs
    return True, 'ok(%+d)' % offs[0], offs


def han(s):
    return re.sub(r'[^\u4e00-\u9fa5A-Za-z0-9]', '', s or '')


def seg_of(qs):
    """找「原卷 + 答案解析段」的分界：返回 (i0, tail, head, med, matched_ratio, ans_ratio)"""
    from difflib import SequenceMatcher
    import statistics
    first = {}
    for i, q in enumerate(qs):
        n = q.get('_num')
        if n and n not in first:
            first[n] = i
    i0 = None
    for i, q in enumerate(qs):
        n = q.get('_num')
        if n and n in first and first[n] < i:
            i0 = i
            break
    if i0 is None:
        return None, [], qs, 0.0, 0.0, 0.0
    tail, head = qs[i0:], qs[:i0]
    hmap = {}
    for q in head:
        n = q.get('_num')
        if n and n not in hmap:
            hmap[n] = q
    rs, matched, ansn = [], 0, 0
    for q in tail:
        if (q.get('answer') or '').strip():
            ansn += 1
        h = hmap.get(q.get('_num'))
        if not h:
            rs.append(0.0)
            continue
        a, b = han(h.get('stem'))[:60], han(q.get('stem'))[:60]
        r = SequenceMatcher(None, a, b).ratio() if len(a) > 6 and len(b) > 6 else 0.0
        rs.append(r)
        if r >= 0.45:
            matched += 1
    med = statistics.median(rs) if rs else 0
    return i0, tail, head, med, matched / max(1, len(tail)), ansn / max(1, len(tail))


def strip_seg(qs, min_tail=5, min_med=0.55, min_mr=0.6):
    """剥「原卷+解析版合体」的答案段：同号吸答案、缺号补题、按题号归位。
       §66n——比逐条相似度合并更稳，且能挡住真多套卷（med/mr 不达标不剥）"""
    from difflib import SequenceMatcher
    i0, tail, head, med, mr, ar = seg_of(qs)
    if i0 is None or len(tail) < min_tail or med < min_med or mr < min_mr:
        return qs, 0
    hmap = {}
    for q in head:
        n = q.get('_num')
        if n and n not in hmap:
            hmap[n] = q
    out = list(head)
    for t in tail:
        n = t.get('_num')
        at = (t.get('answer') or '').strip()
        h = hmap.get(n)
        if h is not None:
            a, b = han(h.get('stem'))[:60], han(t.get('stem'))[:60]
            r = SequenceMatcher(None, a, b).ratio() if len(a) > 6 and len(b) > 6 else 0.0
            ah = (h.get('answer') or '').strip()
            if r >= 0.45 or (not ah and at):
                if not ah and at:
                    h['answer'] = t['answer']
                if not (h.get('analysis') or '').strip() and t.get('analysis'):
                    h['analysis'] = t['analysis']
            continue                       # 题号已在原卷：只吸答案，绝不新增同号题
        if n:                              # 原卷漏了该题号 → 由答案段补入
            hmap[n] = t
            out.append(t)
    return out, len(qs) - len(out)


def order_by_num(qs):
    """按题号数值归位并重编 seq（只对纯数字题号生效）"""
    try:
        qs.sort(key=lambda q: float(q.get('_num')))
    except Exception:
        return qs
    for i, q in enumerate(qs, 1):
        q['seq'] = i
    return qs


def merge_dup_by_num(qs):
    """同题号二次出现（题干汉字序列高度相似）→ 合并，答案取解析版那条"""
    from difflib import SequenceMatcher
    groups = {}
    for q in qs:
        n = q.get('_num')
        if n:
            groups.setdefault(n, []).append(q)
    drop = set()
    for g in groups.values():
        if len(g) < 2:
            continue
        base = max(g, key=lambda q: len(han(q.get('stem'))))
        ba = han(base.get('stem'))[:60]
        for q in g:
            if q is base:
                continue
            b = han(q.get('stem'))[:60]
            if len(ba) < 3 or len(b) < 3:
                same = bool(ba) and ba == b and not (
                    (base.get('answer') or '').strip() and (q.get('answer') or '').strip())
            else:
                same = SequenceMatcher(None, ba, b).ratio() >= 0.45
            if same:
                if not (base.get('answer') or '').strip() and (q.get('answer') or '').strip():
                    base['answer'] = q['answer']
                if not (base.get('analysis') or '').strip() and q.get('analysis'):
                    base['analysis'] = q['analysis']
                drop.add(id(q))
    out = [q for q in qs if id(q) not in drop]
    for i, q in enumerate(out, 1):
        q['seq'] = i
    return out, len(drop)


def answer_from_file(apath, subj='数学', cache={}):
    if apath in cache:
        return cache[apath]
    r = {'id': -9000, 'path': apath, 'name': os.path.basename(apath),
         'ext': os.path.splitext(apath)[1].lower(), 'subject': subj, 'unit': ''}
    st, qs, msg, _qual = P.parse_resource(r)[:4]
    amap, dupe = {}, 0
    for q in qs:
        n, a = q.get('_num'), (q.get('answer') or '').strip()
        if not n or not a:
            continue
        if n in amap:
            dupe += 1
            continue
        if not P._ans_sane(q, a):
            continue
        amap[n] = a
    cache[apath] = (amap, len(qs), dupe, st)
    return cache[apath]


def norm2(s):
    if isinstance(s, (list, tuple, dict)):
        s = json.dumps(s, ensure_ascii=False)
    s = re.sub(r'【IMG:[^】]*】|【FIG:[^】]*】', '', str(s or ''))
    return re.sub(r'[\s\u3000]', '', s)


def diff_bank(qs, bankrows):
    """五类差异：题干不同/答案不同/选项不同/仅新解析有/仅库里有"""
    from difflib import SequenceMatcher
    bmap = {}
    for q in bankrows:
        bmap.setdefault(str(q['src_seq'] or '').strip(), q)
    out = []
    for q in qs:
        n = str(q.get('_num') or '').strip()
        bq = bmap.get(n)
        if not bq:
            out.append(['仅新解析有', n, q.get('stem'), '', q.get('answer') or '', '', ''])
            continue
        s1, s2 = norm2(q.get('stem'))[:80], norm2(bq['stem'])[:80]
        r = SequenceMatcher(None, s1, s2).ratio() if s1 and s2 else 0
        if r < 0.85:
            out.append(['题干不同', n, q.get('stem'), bq['stem'], q.get('answer') or '', bq['answer'] or '', '%.2f' % r])
            continue
        a1, a2 = (q.get('answer') or '').strip(), (bq['answer'] or '').strip()
        if a1 and a2 and norm2(a1) != norm2(a2):
            out.append(['答案不同', n, q.get('stem'), bq['stem'], a1, a2, ''])
        o1, o2 = norm2(q.get('options') or ''), norm2(bq['options'] or '')
        if o1 and o2 and o1 != o2:
            out.append(['选项不同', n, q.get('stem'), bq['stem'], a1, a2, ''])
    seen = {str(q.get('_num') or '').strip() for q in qs}
    for n, bq in bmap.items():
        if n not in seen:
            out.append(['仅库里有', n, '', bq['stem'], '', bq['answer'] or '', ''])
    return out


def run(limit=0, only=''):
    files = []
    for r, _d, fs in os.walk(ROOT):
        for f in fs:
            if f.lower().endswith(('.pdf', '.docx', '.doc')):
                files.append(os.path.join(r, f))
    files.sort()
    groups = {}
    for p in files:
        groups.setdefault(os.path.dirname(p), []).append(p)

    rows = []
    alldiff = []
    hashes = {}
    t0 = time.time()
    done = 0
    con = sqlite3.connect(r'E:\jin\netclass\data\app.db', timeout=60)
    con.row_factory = sqlite3.Row
    for d, ps in groups.items():
        amap_files = {}
        for p in ps:
            nm = os.path.splitext(os.path.basename(p))[0]
            if kind_of(nm) == 'answer':
                amap_files.setdefault(core_of(nm), []).append(p)
        for p in ps:
            nm = os.path.splitext(os.path.basename(p))[0]
            k = kind_of(nm)
            pair = [x for x in amap_files.get(core_of(nm), []) if x != p]
            if k == 'answer' and not pair:
                k = 'paper'          # 无配对答案卷 → 当作自带解析的题目卷
            if k != 'paper':
                rows.append(dict(name=nm, path=p, kind=k, note='', npages=page_count(p),
                                 nq=0, nans=0, strict='-', cov='-', verdict='不入库',
                                 why='非试卷' if k == 'nonpaper' else '答案卷（作答案源）'))
                continue
            if only and only not in p:
                continue
            done += 1
            if limit and done > limit:
                break
            if os.path.getsize(p) > 50 * 1024 * 1024:
                rows.append(dict(name=nm, path=p, kind=k, npages=page_count(p), nq=0, nans=0,
                                 strict='-', cov='-', verdict='不入库',
                                 why='整本教辅（体积>50MB），非套卷，本批跳过'))
                print('[%3d] %-8s %s' % (done, '跳过', nm[:40]))
                continue
            h = hashlib.md5(open(p, 'rb').read()).hexdigest()
            if h in hashes:
                rows.append(dict(name=nm, path=p, kind=k, npages=page_count(p), nq=0, nans=0,
                                 strict='-', cov='-', verdict='不入库',
                                 note='同 hash 于 ' + hashes[h][:40], why='重复文件（内容与另一份相同）'))
                print('[%3d] %-8s %s' % (done, '重复', nm[:40]))
                continue
            hashes[h] = nm
            rid = -100000 - done
            r = {'id': rid, 'path': p, 'name': os.path.basename(p),
                 'ext': os.path.splitext(p)[1].lower(), 'subject': '数学', 'unit': ''}
            st, qs, msg, qual = P.parse_resource(r)[:4]
            n_dup2 = 0
            seg_drop = 0
            if qs:
                qs, seg_drop = strip_seg(qs)          # ① 剥答案段
                qs, n_dup2 = merge_dup_by_num(qs)     # ② 合并残余重复
                qs = order_by_num(qs)                 # ③ 按题号归位
            npages = page_count(p)
            nq = len(qs)
            # 题号严格性 / 多套卷
            loops = loop_points(qs)
            # 回环点 ≥3 且每个回环点之后仍有 ≥8 题，才像「真多套卷」；
            # 否则多半是文末答案段带题号串进来，不能判 multi（§65.1）
            segmulti = ''
            if len(loops) >= 3 and all(len(qs) - p >= 8 for p in loops):
                segmulti = 'multi_unseg'
            ok_strict, why_s, offs = strict_of(qs)
            # 答案：卷内已填 + 配对文件补
            cand = 0
            for q in qs:
                a = (q.get('answer') or '').strip()
                if a:
                    sane, _w = P._ans_sane(q, a, why=True)
                    if not sane:
                        q['answer'] = None
            nans_in = sum(1 for q in qs if (q.get('answer') or '').strip())
            src = '卷内答案段' if nans_in else '无'
            paired = ''
            if pair:
                apath = pair[0]
                amap, _anq, dupe, ast = answer_from_file(apath, '数学')
                if amap:
                    paired = os.path.basename(apath)
                    for q in qs:
                        if (q.get('answer') or '').strip():
                            continue
                        n = q.get('_num')
                        if not n or n not in amap:
                            continue
                        cand += 1
                        v = amap[n]
                        sane, _w = P._ans_sane(q, v, why=True)
                        if sane:
                            q['answer'] = v
            nans = sum(1 for q in qs if (q.get('answer') or '').strip())
            if nans_in and paired:
                src = '卷内答案段+配对'
            elif paired:
                src = '配对:' + paired[:28]
            # 原卷对照
            try:
                pairs, verdict = OC.check_file(p, qs, subsup=False)
            except Exception as e:
                pairs, verdict = [], 'err:%s' % e
            hit = sum(1 for _s, _n, c in pairs if c >= OC.MINCOV)
            cov = hit / max(1, len(pairs))
            soft = sum(1 for _s, _n, c in pairs if c < 0.10 and len(qs[_s - 1].get('stem') or '') > 10)
            # 解析不足四判据
            short = []
            if npages and npages >= 10 and nq < 8:
                short.append('页≥10 但题<%d' % 8)
            if npages and npages >= 20 and nq / npages < 0.6:
                short.append('页均%.1f<0.6' % (nq / npages))
            if pairs and hit < 8 and nq >= 10:
                short.append('绝对匹配<%d' % 8)
            # 库内对比
            bank = con.execute('SELECT id,question_count FROM resources WHERE name=? LIMIT 1',
                               (os.path.basename(p),)).fetchone()
            nbank = bank['question_count'] if bank else 0
            ndiff = 0
            med = None
            samestem = 0
            if bank:
                br = con.execute('SELECT src_seq,stem,answer,options FROM questions WHERE resource_id=? ORDER BY seq,id',
                                 (bank['id'],)).fetchall()
                if br:
                    dl = diff_bank(qs, br)
                    ndiff = len(dl)
                    sims = [float(it[6]) for it in dl if it[6]]
                    if sims:
                        import statistics as _st
                        med = _st.median(sims)
                        samestem = sum(1 for s in sims if s >= 0.85)
                    for it in dl:
                        alldiff.append([nm, bank['id']] + it)
            # 判定
            if st in ('failed', 'scanned') or not nq:
                verdict, why = '不入库', '解析失败:%s' % (msg or st)[:40]
            elif segmulti:
                verdict, why = '不入库', '多套卷未分段'
            elif short:
                verdict, why = '需确认', '解析不足：' + '；'.join(short)
            elif nq and nans / nq < 0.80:
                verdict, why = '需确认', '答案不全 %.0f%%（%d/%d）' % (nans / nq * 100, nans, nq)
            elif not ok_strict:
                verdict, why = '需确认', '序号不严格：' + why_s
            elif cov < 0.60:
                verdict, why = '不入库', '对照率 %.0f%%' % (cov * 100)
            elif soft and pairs and soft / len(pairs) > 0.30:
                verdict, why = '需确认', '待人工核 %.0f%%' % (soft / len(pairs) * 100)
            else:
                if nbank == 0:
                    verdict, why = '可入库', 'strict+对照%.0f%%+库内无同名' % (cov * 100)
                elif ndiff == 0:
                    verdict, why = '不入库', '库内已有同名卷且与库零差异（无需重复入库）'
                elif med is not None and samestem == 0 and med < 0.50:
                    verdict, why = '可入库', '同名异卷（题干中位相似%.2f），作新增卷入库' % med
                else:
                    verdict, why = '需确认', '与库有差异 %d 条' % ndiff
            rows.append(dict(name=nm, path=p, kind='paper', note=paired[:40], npages=npages, nq=nq,
                             nans=nans, cand=cand, strict='ok' if ok_strict else why_s,
                             cov='%.0f%%' % (cov * 100) if pairs else '-', softn=soft,
                             nbank=nbank, ndiff=ndiff, verdict=verdict, why=why, msg=(msg or '')[:60],
                             secs=round(time.time() - t0, 1)))
            print('[%3d] %-8s %-4s nq=%-3d ans=%-3d cov=%-4s %-6s %s' % (
                done, verdict, 'S' if ok_strict else 'x', nq, nans,
                '%.0f%%' % (cov * 100) if pairs else '-', why[:26], nm[:32]))

    ts = time.strftime('%Y%m%d_%H%M%S')
    con.close()
    out = os.path.join(OUT, 'D7B_七下数学_%s.csv' % ts)
    keys = ['name', 'kind', 'npages', 'nq', 'nans', 'cand', 'strict', 'cov', 'softn', 'nbank',
            'ndiff', 'verdict', 'why', 'note', 'msg', 'path', 'secs']
    with open(out, 'w', encoding='utf-8-sig', newline='') as f:
        w = csv.DictWriter(f, fieldnames=keys, extrasaction='ignore')
        w.writeheader()
        for r in rows:
            w.writerow(r)
    dout = os.path.join(OUT, 'D7B_差异明细_%s.csv' % ts)
    with open(dout, 'w', encoding='utf-8-sig', newline='') as f:
        w = csv.writer(f)
        w.writerow(['卷名', '库rid', '差异类型', '卷面题号', '新题干', '库题干', '新答案', '库答案', '题干相似度'])
        for it in alldiff:
            w.writerow(it)
    print('\n明细 -> %s' % out)
    print('差异 -> %s (%d 条)' % (dout, len(alldiff)))
    from collections import Counter
    print(Counter([r['verdict'] for r in rows]))


if __name__ == '__main__':
    lim = 0
    only = ''
    if '--limit' in sys.argv:
        lim = int(sys.argv[sys.argv.index('--limit') + 1])
    if '--only' in sys.argv:
        only = sys.argv[sys.argv.index('--only') + 1]
    run(lim, only)

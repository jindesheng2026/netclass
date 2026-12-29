# -*- coding: utf-8 -*-
"""D264 入库：只做增量（追加库里没有的题 + 补库里空答案），绝不删题、绝不覆盖

规则：
  · 目标卷 = 原卷资源（答案卷先配对原卷）；配对不到就挂自己
  · 库里已有题（题干相似 ≥0.85 且 30 字前缀相同）→ 不动，仅在库里答案为空时补答案
  · 库里没有的题 → 先做全库指纹查重（dedupe），命中就跳过，不制造重复题
  · 新题图片从影子解析目录搬到正式 media，文件名加 d26_<rid>_ 前缀，题干标记同步改
  · 新题 cov<0.6 的落库但 pickable=0 并打 orig_unverified；其余 pickable=1
  · 全程记录备份 json（新增 qid、补答案原值），可回滚

用法：
  python tools/_d264_apply.py            # 只算，不写
  python tools/_d264_apply.py --apply    # 真写
"""
import sys, os, re, json, time, shutil, sqlite3
sys.path.insert(0, r'E:\jin\netclass')
sys.stdout.reconfigure(encoding='utf-8')
import parser as P, origcheck as OC, textkit, map_paper as MP, dedupe

ROOT = r'E:\jin\netclass'
DB = os.path.join(ROOT, 'data', 'app.db')
MED = os.path.join(ROOT, 'data', 'media')
TMP = os.path.join(ROOT, 'data', 'media', '_d264tmp')
BAK = os.path.join(ROOT, 'data', 'backup')
os.makedirs(TMP, exist_ok=True)
os.makedirs(BAK, exist_ok=True)
P.MEDIA_DIR = TMP

APPLY_RIDS = [734845, 737554, 732928, 7458, 53658, 45523, 18128, 732534,
              16062, 56788, 56718, 27633, 6258, 6259, 6256]
SKIP_RIDS = [736336, 733195, 735004, 25278, 732426]

ANS_WORD = re.compile(r'答案|解析|评分标准|参考答案|解析版|详解')
ANS_TAIL = re.compile(r'[（(【\[]?\s*(答案解析|参考答案|评分标准|答案|解析版|解析|原卷版|含答案|及解析|详解)\s*[）)】\]]?\s*$')
MARK = OC.MARK
NONPAPER = re.compile(r'讲义|知识清单|知识点|答题卡|答题纸|复习提纲|提纲|学案|教案|导学|笔记|手抄|手册|考点梳理|思维导图|教材|课本|目录|清单')
PAPER_WORD = re.compile(r'试卷|试题|测试|模拟|真题|联考|统考|期中|期末|单元|月考|专练|专项|练习')
IMGREF = re.compile(r'【(?:IMG|FIG):([^】]+)】')
DIRTY = re.compile(r'【(?:IMG|FIG):')


def norm(s):
    if isinstance(s, (list, tuple, dict)):
        s = json.dumps(s, ensure_ascii=False)
    s = re.sub(r'【(?:IMG|FIG):[^】]+】', '', s or '')
    return re.sub(r'[\s\u3000\xa0]', '', s)


def core_of(fn):
    b = os.path.splitext(os.path.basename(fn))[0]
    for _ in range(4):
        b2 = ANS_TAIL.sub('', b).strip()
        b2 = re.sub(r'[【\[（(]?\s*\d{1,3}\s*页\s*[】\]）)]?\s*$', '', b2).strip()
        if b2 == b:
            break
        b = b2
    return re.sub(r'[\s\-_（）()【】\[\]·+]+', '', b)


def digits_of(s):
    s = re.sub(r'\d{1,3}\s*页', '', s or '')
    return sorted(re.findall(r'\d{1,4}', s))


def is_answer_name(name):
    b = os.path.splitext(os.path.basename(name or ''))[0]
    if re.search(r'[及与含带]\s*答案|含解析', b):
        return False
    if re.search(r'原卷版|原卷|学生版', b):
        return False
    if re.search(r'[（(【\[]\s*(答案解析|参考答案|评分标准|答案|解析版|解析)\s*[）)】\]]?\s*$', b):
        return True
    if re.search(r'解析|答案|评分标准|详解', b) and not PAPER_WORD.search(ANS_TAIL.sub('', b)):
        return True
    return False


def parse_ans(lines):
    ans = {}
    for i, t in enumerate(lines):
        nums = re.findall(r'\d{1,3}', t or '')
        if len(nums) >= 5 and len(re.findall(r'\d{1,3}\s*[|｜]', t)) >= 5:
            nn = [int(x) for x in nums]
            if all(nn[k + 1] == nn[k] + 1 for k in range(len(nn) - 1)):
                for j in range(i + 1, min(i + 3, len(lines))):
                    a = re.findall(r'[A-D]\b', lines[j] or '')
                    if len(a) >= len(nn) - 1:
                        for k, v in enumerate(nn[:len(a)]):
                            ans.setdefault(v, a[k].upper())
                        break
    for n, ch in re.findall(r'(?<![\d.])(\d{1,3})\s*[.．、:：]\s*([A-D])(?![A-Za-z])', '\n'.join(lines)):
        ans.setdefault(int(n), ch.upper())
    cur = None
    for t in lines:
        t2 = (t or '').strip()
        m = re.match(r'^(?:例|【例）\s*)?(\d{1,3})\s*[．.、]', t2)
        if m:
            cur = int(m.group(1))
        if cur is None:
            continue
        a = re.search(r'【答案】\s*([A-D])|答案\s*[：:]\s*([A-D])|故选[：: ]?\s*([A-D])', t2)
        if a:
            ans.setdefault(cur, (a.group(1) or a.group(2) or a.group(3)).upper())
    return ans


def ans_from_lines(lines):
    if not lines:
        return {}
    idxs = [i for i, l in enumerate(lines) if P.ANS_HEAD.match((l or '').strip())]
    if idxs:
        d = parse_ans(lines[idxs[-1]:])
        if d:
            return d
    try:
        i0 = P.detect_answer_start(lines)
    except Exception:
        i0 = None
    if i0 is not None:
        d = parse_ans(lines[i0:])
        if d:
            return d
    return parse_ans(lines)


def _qno(q):
    v = q.get('_num')
    if v is None:
        v = q.get('_paper_no')
    try:
        return int(v)
    except Exception:
        return None


def find_paper_of_answer(ans_path):
    d = os.path.dirname(ans_path)
    core = core_of(ans_path)
    if len(core) < 8 or not os.path.isdir(d):
        return None
    cands = []
    for fn in os.listdir(d):
        if not fn.lower().endswith(('.pdf', '.docx', '.doc')) or fn.startswith('~$'):
            continue
        if os.path.join(d, fn) == ans_path or is_answer_name(fn):
            continue
        c2 = core_of(fn)
        if c2 == core:
            cands.append((1.0, fn))
        elif digits_of(c2) == digits_of(core) and \
                __import__('difflib').SequenceMatcher(None, core, c2).ratio() >= 0.96:
            cands.append((__import__('difflib').SequenceMatcher(None, core, c2).ratio(), fn))
    cands.sort(reverse=True)
    return os.path.join(d, cands[0][1]) if cands else None


def page_count(path):
    try:
        import pymupdf
        d = pymupdf.open(path)
        n = d.page_count
        d.close()
        return n
    except Exception:
        return 0


def shadow_dedup(qs):
    keep, seen, n = [], {}, 0
    for q in qs:
        k = norm(q.get('stem'))[:12]
        if len(k) >= 6 and k in seen and (q.get('_cov') or 0) < 0.5:
            prev = seen[k]
            if not (prev.get('answer') or '').strip() and (q.get('answer') or '').strip():
                prev['answer'] = q['answer']
                prev['has_answer'] = True
            n += 1
            continue
        if len(k) >= 6:
            seen.setdefault(k, q)
        keep.append(q)
    for i, q in enumerate(keep, 1):
        q['seq'] = i
    return keep, n


def strict_map(qs):
    nos = [_qno(q) for q in qs]
    if not qs:
        return 'noblocks', '无题'
    if any(n is None for n in nos):
        return 'unverified', '题号缺失%d题' % sum(1 for n in nos if n is None)
    if len(set(nos)) != len(nos):
        return 'unverified', '题号重复%d处' % (len(nos) - len(set(nos)))
    offs = {n - (i + 1) for i, n in enumerate(nos)}
    if len(offs) > 1:
        return 'unverified', '偏移不一致%s' % (sorted(offs)[:4],)
    return 'strict', '偏移%+d' % list(offs)[0]


def paper_cov(lines, qs):
    blocks = OC.paper_blocks(lines or [])
    if len(blocks) < 3:
        for q in qs:
            q['_cov'] = 0.0
        return
    pairs = MP.align(qs, blocks)
    cov = {id(q): (n, c) for q, n, c in pairs}
    for q in qs:
        n, c = cov.get(id(q), (None, 0.0))
        q['_paper_no'], q['_cov'] = n, c


def dirty_answer(a):
    a = (a or '').strip()
    if not a:
        return False
    if DIRTY.search(a):
        return True
    if a.count('（') != a.count('）') or a.count('(') != a.count(')'):
        return True
    if re.match(r'^\d{1,3}\s*[．.、]', a):
        return True
    return len(a) > 60


def prepare(con, rid):
    """影子解析一卷，返回 (qs, tgt_path, tgt_rid, kind, seqok, ratio, note)"""
    v = con.execute('SELECT id,name,path,subject,ext,is_answer_key FROM resources WHERE id=?', (rid,)).fetchone()
    if not v:
        return None
    nm, path = v['name'], v['path']
    is_ans = bool(v['is_answer_key']) or is_answer_name(nm)
    tgt = dict(v)
    note = ''
    unpaired = False
    if is_ans:
        p2 = find_paper_of_answer(path)
        if p2:
            tgt['path'] = p2
            tgt['name'] = os.path.basename(p2)
            note = '答案卷→原卷'
        else:
            unpaired = True
            note = '答案卷未配到原卷，不新增题'
    tgt_rid = rid
    if tgt['path'] != path:
        r2 = con.execute('SELECT id FROM resources WHERE path=? AND id<>?', (tgt['path'], rid)).fetchone()
        if r2:
            tgt_rid = r2['id']
    try:
        res = P.parse_resource(dict(tgt))
        qs = res[1]
    except Exception as e:
        print('  %s 解析失败 %s' % (rid, str(e)[:40]))
        return None
    if not qs:
        return None
    subsup = any(k in (v['subject'] or '') for k in ('化学', '科学', '物理'))
    try:
        lines, _ = textkit.extract_text_lines(tgt['path'], TMP, 'd264_%d' % rid, subsup=subsup)
    except Exception:
        lines = []
    paper_cov(lines, qs)
    qs, _n = shadow_dedup(qs)
    paper_cov(lines, qs)

    # 答案（卷内 → 同目录 → 无）
    amap = {}
    if tgt['path'] != path:
        try:
            al, _ = textkit.extract_text_lines(path, TMP, 'd264a_%d' % rid, subsup=subsup)
            amap = ans_from_lines(al)
        except Exception:
            pass
    if not amap:
        amap = ans_from_lines(lines)
    if not amap:
        d = os.path.dirname(path)
        for fn in os.listdir(d) if os.path.isdir(d) else []:
            if not fn.lower().endswith(('.pdf', '.docx')) or fn.startswith('~$'):
                continue
            if not is_answer_name(fn):
                continue
            c2 = core_of(fn)
            if c2 != core_of(path):
                continue
            try:
                al, _ = textkit.extract_text_lines(os.path.join(d, fn), TMP, 'd264b_%d' % rid, subsup=subsup)
                amap = ans_from_lines(al)
                if amap:
                    note += ' 同目录答案:%s' % fn[:20]
                    break
            except Exception:
                pass
    seqok, smsg = strict_map(qs)
    if seqok == 'strict' and amap:
        for q in qs:
            pn = _qno(q)
            if pn is None or pn not in amap or (q.get('answer') or '').strip():
                continue
            if dirty_answer(amap[pn]):
                continue
            q['answer'] = amap[pn]
            q['has_answer'] = True

    blocks = OC.paper_blocks(lines or [])
    hard = sum(1 for q in qs if (q.get('_cov') or 0) < OC.MINCOV)
    ratio = (len(qs) - hard) / max(1, len(qs))
    kind = 'nonpaper' if (NONPAPER.search(nm) and not PAPER_WORD.search(nm)) else 'paper'
    return qs, tgt['path'], tgt_rid, kind, seqok, ratio, note, unpaired


def match_bank(bank, qs):
    """同 diff 的匹配：返回 (匹配上的 q 集合, 未匹配 q 列表)"""
    import difflib
    idx = {}
    for b in bank:
        idx.setdefault(norm(b['stem'])[:30], b)
    used, pairs, new = set(), [], []
    for q in qs:
        k = norm(q.get('stem'))[:30]
        b = idx.get(k)
        if b is None or b['id'] in used:
            b = None
            for c in bank:
                if c['id'] not in used and \
                        difflib.SequenceMatcher(None, k, norm(c['stem'])[:30]).ratio() >= 0.85:
                    b = c
                    break
        if b is None:
            new.append(q)
        else:
            used.add(b['id'])
            pairs.append((q, b))
    return pairs, new, [b for b in bank if b['id'] not in used]


def move_images(q, src_rid, dst_rid):
    src_dir = os.path.join(TMP, str(src_rid))
    dst_dir = os.path.join(MED, str(dst_rid))
    os.makedirs(dst_dir, exist_ok=True)
    stem = q.get('stem') or ''
    fns = list(dict.fromkeys(list(q.get('images') or []) + IMGREF.findall(stem)))
    out, moved = [], 0
    for fn in fns:
        src = os.path.join(src_dir, fn)
        if os.path.exists(src):
            newfn = 'd26_%d_%s' % (dst_rid, fn[-70:])
            dst = os.path.join(dst_dir, newfn)
            if not os.path.exists(dst):
                shutil.copy2(src, dst)
                moved += 1
            stem = stem.replace('【IMG:%s】' % fn, '【IMG:%s】' % newfn)
            stem = stem.replace('【FIG:%s】' % fn, '【FIG:%s】' % newfn)
            out.append(newfn)
        elif fn in (q.get('images') or []):
            out.append(fn)
    q['stem'], q['images'] = stem, out
    return moved


def difficulty_of(name):
    if re.search(r'拔尖|培优|提升|压轴|竞赛|挑战|B卷', name or ''):
        return '难'
    if re.search(r'基础|夯实|A卷|易错|入门', name or ''):
        return '易'
    return '中'


def main():
    do = '--apply' in sys.argv
    con = sqlite3.connect(DB, timeout=180)
    con.row_factory = sqlite3.Row
    con.execute('PRAGMA journal_mode=WAL')

    stamp = time.strftime('%Y%m%d_%H%M%S')
    bak_new, bak_ans, report = [], [], []
    t0 = time.time()

    for rid in APPLY_RIDS:
        r = con.execute('SELECT name FROM resources WHERE id=?', (rid,)).fetchone()
        prep = prepare(con, rid)
        if not prep:
            print('%-6s 跳过（解析失败/无题）' % rid)
            continue
        qs, tgt_path, tgt_rid, kind, seqok, ratio, note, unpaired = prep
        vv = con.execute('SELECT name FROM resources WHERE id=?', (tgt_rid,)).fetchone()
        tgt_name = vv['name'] if vv else ''
        bank = [dict(x) for x in con.execute(
            'SELECT id,seq,stem,answer,options FROM questions WHERE resource_id=? ORDER BY seq,id', (tgt_rid,))]
        pairs, new, only_bank = match_bank(bank, qs)

        # 全库查重（不含目标卷）
        dups = dedupe.check_questions(con, new, exclude_rid=tgt_rid)
        dup_seq = {d['seq'] for d in dups}
        ins = [q for q in new if q.get('seq') not in dup_seq]
        if unpaired or kind == 'nonpaper':
            ins = []
        skipped = len(new) - len(ins)

        # 补空答案：只在序号严格对应的卷做，且只补库里空着、新答案不脏的
        fill = []
        if seqok == 'strict':
            for q, b in pairs:
                a = (q.get('answer') or '').strip()
                if a and not (b['answer'] or '').strip() and not dirty_answer(a):
                    fill.append((b['id'], a, q))

        nimg = 0
        if do:
            for q in ins:
                nimg += move_images(q, rid, tgt_rid)
        else:
            nimg = sum(len(set(list(q.get('images') or []) + IMGREF.findall(q.get('stem') or '')))
                       for q in ins)

        print('%-6s →%-6s %-10s 序号%-10s 对照%.0f%% │ 库里%d 匹配%d 新增%d 重复跳过%d 补答案%d 图%d'
              % (rid, tgt_rid, kind, seqok, ratio * 100, len(bank), len(pairs),
                 len(ins), skipped, len(fill), nimg))
        report.append({'rid': rid, 'tgt': tgt_rid, 'tgt_name': tgt_name, 'kind': kind,
                       'seqok': seqok, 'ratio': round(ratio, 3), 'bank': len(bank),
                       'matched': len(pairs), 'insert': len(ins), 'dup_skip': skipped,
                       'fill': len(fill), 'img': nimg, 'note': note})

        if not do:
            continue

        maxseq = con.execute('SELECT COALESCE(MAX(seq),0) m FROM questions WHERE resource_id=?',
                            (tgt_rid,)).fetchone()['m']
        diffi = difficulty_of(tgt_name)
        tn = time.strftime('%Y-%m-%d %H:%M:%S')
        ins_ids = []
        for i, q in enumerate(ins, 1):
            ans = q.get('answer') or ''
            src = q.get('_num') if isinstance(q.get('_num'), int) else q.get('seq')
            cur = con.execute(
                'INSERT INTO questions(resource_id,seq,src_seq,qtype,stem,options,answer,analysis,'
                'points,score,difficulty,images,has_answer,pickable)'
                ' VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?)',
                (tgt_rid, maxseq + i, src, q.get('qtype') or 'fill', q.get('stem') or '',
                 json.dumps(q.get('options') or [], ensure_ascii=False), ans,
                 q.get('analysis') or '', json.dumps(q.get('points') or [], ensure_ascii=False),
                 q.get('score'), diffi, json.dumps(q.get('images') or [], ensure_ascii=False),
                 1 if ans.strip() else 0,
                 1 if (q.get('_cov') or 0) >= OC.MINCOV else 0))
            qid = cur.lastrowid
            ins_ids.append(qid)
            bak_new.append({'qid': qid, 'rid': tgt_rid, 'src_seq': src, 'cov': q.get('_cov'),
                            'stem': (q.get('stem') or '')[:80]})
            flag = 'orig_unverified' if (q.get('_cov') or 0) < OC.MINCOV else 'd264_reparse'
            sev = 1
            det = ('原卷对照覆盖率 %.2f（卷面题号 %s）' % (q.get('_cov'), q.get('_paper_no'))
                   if flag == 'orig_unverified' else 'D264 严格对应复核解析新增')
            con.execute('INSERT INTO quality_flags(qid,rid,flag,sev,detail,detected_at,source,active)'
                        ' VALUES(?,?,?,?,?,?,?,1) ON CONFLICT(qid,flag) DO UPDATE SET'
                        ' sev=excluded.sev,detail=excluded.detail,detected_at=excluded.detected_at,'
                        ' source=excluded.source,active=1',
                        (qid, tgt_rid, flag, sev, det, tn, 'd264'))
        dedupe.register_many(con, [(qid, ins[i].get('stem'), ins[i].get('options'), ins[i].get('qtype'))
                                   for i, qid in enumerate(ins_ids)])

        for qid, a, q in fill:
            old = con.execute('SELECT answer FROM questions WHERE id=?', (qid,)).fetchone()['answer']
            con.execute('UPDATE questions SET answer=?, has_answer=1 WHERE id=?', (a, qid))
            bak_ans.append({'qid': qid, 'rid': tgt_rid, 'old': old, 'new': a})
            con.execute('INSERT INTO quality_flags(qid,rid,flag,sev,detail,detected_at,source,active)'
                        ' VALUES(?,?,?,?,?,?,?,1) ON CONFLICT(qid,flag) DO UPDATE SET'
                        ' sev=excluded.sev,detail=excluded.detail,detected_at=excluded.detected_at,'
                        ' source=excluded.source,active=1',
                        (qid, tgt_rid, 'answer_filled_d264', 1, 'D264 按卷面题号补空答案', tn, 'd264'))

        con.execute('UPDATE resources SET question_count=(SELECT COUNT(*) FROM questions WHERE resource_id=?),'
                    ' answer_count=(SELECT COUNT(*) FROM questions WHERE resource_id=? AND has_answer=1)'
                    ' WHERE id=?', (tgt_rid, tgt_rid, tgt_rid))
        con.commit()

    pj = os.path.join(BAK, 'D264_入库_%s.json' % stamp)
    if do:
        with open(pj, 'w', encoding='utf-8') as f:
            json.dump({'new': bak_new, 'answer_filled': bak_ans,
                       'report': report, 'skip_rids': SKIP_RIDS}, f, ensure_ascii=False, indent=1)
    tot = {'insert': sum(x['insert'] for x in report), 'fill': sum(x['fill'] for x in report),
           'dup': sum(x['dup_skip'] for x in report), 'img': sum(x['img'] for x in report)}
    print('\n%s：%d 卷｜新增 %d 题｜补答案 %d 条｜重复跳过 %d 条｜搬图 %d 张｜%.0fs'
          % ('已写入' if do else '试算（未写库）', len(report), tot['insert'], tot['fill'],
             tot['dup'], tot['img'], time.time() - t0))
    if do:
        print('备份 %s' % pj)
    con.close()


if __name__ == '__main__':
    main()

# -*- coding: utf-8 -*-
r"""health_check.py —— 题库体检机制（存量）

范围：池内可出卷的题（pickable=1 且卷未进闸）—— 这是学生真会看到的题。
六类 17 条判据，每条给一个处置口径：

  auto_fix   可批量自动修（明确规则，低误伤）
  auto_block 整卷进闸（缺陷成片，逐题修不值得）
  visual     只能整卷视觉重做
  manual     人工确认后再动（判据有假阳性）
  keep       只登记不处理（结构性，改了更糟）

用法：
  python tools\health_check.py             # 体检 + 出清单
  python tools\health_check.py --full      # 连池外也扫（慢）
"""
import sqlite3, json, re, csv, os, sys, time, collections

DB = r'E:\jin\netclass\data\app.db'
OUTDIR = r'E:\jin\netclass\data\export'
STAMP = time.strftime('%Y%m%d')
FULL = '--full' in sys.argv

IMG_RE = re.compile(r'【(?:IMG|FIG):([^】]+)】')
RE_LETTER = re.compile(r'^[A-H]$')
RE_HEAD_NUM = re.compile(r'^\s*(?:【[^】]{2,4}】)?\s*(\d{1,2})\s*[．.、]')
RE_SOLVE = re.compile(r'^\s*(解|求证|证明|答)\s*[:：]')
RE_AD = re.compile(r'(微信公众号|扫码关注|加微信|微信号|QQ群|乐心教育|邦德教育|升学无忧|关注我们)')

# 判据注册表：key -> (类别, 处置, 说明)
RULES = collections.OrderedDict([
    ('题干含替换符',   ('题面', 'auto_block', '字体缺 ToUnicode，字母塌成 �')),
    ('题干只剩选项行', ('题面', 'auto_fix',   '题干整段丢失，只剩 A. lonely B. happy 这类选项行')),
    ('题干尾部选项残壳', ('题面', 'manual',     '题干尾部挂着选项行且带文字，须人工判断是否同一题')),
    ('题干过短',       ('题面', 'manual',     '正文 <6 字，可能是残句')),
    ('题干是解答开头', ('题面', 'auto_fix',   '以「解：」「证明：」开头，是解析混入')),
    ('题干含广告',     ('题面', 'auto_fix',   '机构名/公众号/二维码说明混入')),
    ('选项数异常',     ('选项', 'manual',     '选择题不足 2 或超过 5 项（图形选项题除外）')),
    ('选项重复',       ('选项', 'auto_fix',   '两个选项内容相同')),
    ('选项含题干残留', ('选项', 'manual',     '选项里出现「故选」「解析」等字样')),
    ('答案缺失',       ('答案', 'keep',       '无答案，题干仍可用；进池但不可判分')),
    ('答案含解析粘连', ('答案', 'auto_fix',   '答案字段带「解析：…」长尾，可截取字母头')),
    ('答案带标点/小写',('答案', 'auto_fix',   '「B。」「c」等，去标点转大写即合法')),
    ('答案非法',       ('答案', 'manual',     '选择题答案根本不是字母')),
    ('答案超出选项数', ('答案', 'auto_fix',   '答案字母 ≥ 选项个数')),
    ('答案全卷雷同',   ('答案', 'manual',     '整卷 ≥8 题答案完全相同，疑似错挂')),
    ('解析题号不符',   ('解析', 'keep',       '材料题组解析合并，搬移会配错')),
    ('解析为空',       ('解析', 'manual',     '解答题没有解析')),
    ('配图缺失',       ('配图', 'auto_block', '题干引用的图片文件不存在')),
    ('配图未引用',     ('配图', 'manual',     '卷目录有图但题干没引用，可能配错')),
    ('题号重复或断裂', ('结构', 'manual',     '同卷 seq 有重复或不连续')),
    ('卷题数异常',     ('结构', 'manual',     '单卷 >60 题，是知识点汇编不是试卷')),
    ('分值异常',       ('结构', 'auto_fix',   'score ≤0 或 >30')),
])


def main():
    t0 = time.time()
    c = sqlite3.connect(DB)
    c.row_factory = sqlite3.Row
    blocked = {r[0] for r in c.execute('select rid from pool_block where coalesce(active,1)=1')}
    res = {r['id']: r for r in c.execute(
        'select id,name,path,subject,grade,stage,question_count,answer_count,quality from resources')}

    where = 'q.pickable=1' if not FULL else '1=1'
    cur = c.execute("""select q.id,q.resource_id,q.seq,q.qtype,q.stem,q.options,q.answer,
                              q.analysis,q.score,q.images
                       from questions q where %s""" % where)

    tag_q = collections.defaultdict(list)      # tag -> [(qid, rid, seq, 片段)]
    tag_res = collections.defaultdict(set)
    stems_by_res = collections.defaultdict(list)
    ans_by_res = collections.defaultdict(list)
    seq_by_res = collections.defaultdict(list)
    imgs_by_res = collections.defaultdict(set)
    ref_by_res = collections.defaultdict(set)
    total = 0

    while True:
        batch = cur.fetchmany(30000)
        if not batch:
            break
        for r in batch:
            rid = r['resource_id']
            if rid in blocked and not FULL:
                continue
            total += 1
            stem = r['stem'] or ''
            ana = r['analysis'] or ''
            ans = (r['answer'] or '').strip()
            qt = r['qtype'] or ''
            seq = r['seq'] or 0
            try:
                olist = [str(x) for x in json.loads(r['options'] or '[]')]
            except Exception:
                olist = []
            ne = [x for x in olist if x.strip()]
            hit = []

            # ---- 题面 ----
            if '\ufffd' in stem:
                hit.append('题干含替换符')
            _hasopts = ('A.' in stem or 'A．' in stem) and ('B.' in stem or 'B．' in stem) and ('C.' in stem or 'C．' in stem)
            if _hasopts:
                if re.match(r'^\s*[（(]?\s*A\s*[.．]', stem) and len(stem) < 260:
                    hit.append('题干只剩选项行')
                elif re.search(r'[（(]\s*[)）]\s*A\s*[.．]', stem) or re.search(r'A\s*[.．]\s*B\s*[.．]\s*C\s*[.．]', stem):
                    hit.append('题干尾部选项残壳')
                elif len(stem) < 260:
                    hit.append('题干只剩选项行')
            if len(re.sub(r'\s+', '', stem)) < 6:
                hit.append('题干过短')
            if RE_SOLVE.match(stem):
                hit.append('题干是解答开头')
            if RE_AD.search(stem):
                hit.append('题干含广告')

            # ---- 选项 ----
            if qt in ('choice', 'multi'):
                if not (2 <= len(ne) <= 5):
                    if not ('【IMG:' in stem and not ne):
                        hit.append('选项数异常')
                if len(ne) >= 2:
                    s = [re.sub(r'\s+', ' ', x).strip() for x in ne]
                    if len(set(s)) < len(s):
                        hit.append('选项重复')
                subj = (res.get(rid)['subject'] or '') if rid in res else ''
                if subj not in ('语文', '政治', '历史', '地理') and any(
                        ('故选' in x) or re.match(r'^\s*解析', x) for x in ne):
                    hit.append('选项含题干残留')

            # ---- 答案 ----
            if not ans:
                hit.append('答案缺失')
            elif len(ans) > 8 and re.match(r'^[A-H]{1,6}\s*[。\.、]?\s*(解析|分析|详解|【)', ans):
                hit.append('答案含解析粘连')
            elif qt in ('choice', 'multi'):
                core = re.sub(r'[\s。\.、,，]', '', ans).upper()
                if re.fullmatch(r'[A-H]{1,6}', core):
                    if core != ans:
                        hit.append('答案带标点/小写')
                    elif len(ne) and any(ord(ch) - 65 >= len(ne) for ch in core):
                        hit.append('答案超出选项数')
                else:
                    hit.append('答案非法')

            # ---- 解析 ----
            m = RE_HEAD_NUM.match(ana)
            if m and seq and int(m.group(1)) != int(seq):
                hit.append('解析题号不符')
            if qt == 'solve' and len(re.sub(r'\s+', '', ana)) < 10:
                hit.append('解析为空')

            # ---- 结构 ----
            sc = r['score']
            try:
                scf = float(sc)
            except Exception:
                scf = 0.0
            if scf <= 0 or scf > 30:
                hit.append('分值异常')

            # 供卷级判据用的原料
            stems_by_res[rid].append(re.sub(r'\s+', '', stem))
            if qt in ('choice', 'multi'):
                ans_by_res[rid].append(ans)
            seq_by_res[rid].append(seq)
            for fn in IMG_RE.findall(stem):
                ref_by_res[rid].add(fn)

            if hit:
                for t in hit:
                    tag_q[t].append((r['id'], rid, seq, stem[:80].replace('\n', ' ')))
                    tag_res[t].add(rid)
    c.close()

    # ---- 卷级判据：答案全卷雷同 / 同卷重复题 / 配图缺失 ----
    for rid, alist in ans_by_res.items():
        if len(alist) >= 8 and len(set(alist)) == 1 and alist[0]:
            tag_q['答案全卷雷同'].append((0, rid, 0, '答案全是 %s（%d 题）' % (alist[0], len(alist))))
            tag_res['答案全卷雷同'].add(rid)

    dup_cnt = 0
    for rid, sl in stems_by_res.items():
        cnt = collections.Counter(x for x in sl if len(x) >= 10)
        for s, n in cnt.items():
            if n >= 2:
                dup_cnt += n - 1
                tag_q['题号重复或断裂'].append((0, rid, 0, '同卷重复题×%d：%s' % (n, s[:40])))
                tag_res['题号重复或断裂'].add(rid)
    for rid, sl in seq_by_res.items():
        if len(sl) != len(set(sl)):
            tag_q['题号重复或断裂'].append((0, rid, 0, 'seq 有重复'))
            tag_res['题号重复或断裂'].add(rid)
        if len(sl) > 60:
            tag_q['卷题数异常'].append((0, rid, len(sl), '单卷 %d 题' % len(sl)))
            tag_res['卷题数异常'].add(rid)

    miss = 0
    for rid, refs in ref_by_res.items():
        if not refs:
            continue
        d = os.path.join(r'E:\jin\netclass\data\media', str(rid))
        try:
            have = set(os.listdir(d))
        except Exception:
            have = set()
        lost = [f for f in refs if f not in have]
        if lost:
            miss += len(lost)
            tag_q['配图缺失'].append((0, rid, len(lost), '缺 %d 张：%s' % (len(lost), ','.join(list(lost)[:3]))))
            tag_res['配图缺失'].add(rid)

    # ---- 汇总 ----
    print('体检范围：%s，共 %d 题，%.1fs\n' % ('全库' if FULL else '池内可出卷', total, time.time() - t0))
    print('%-14s %-4s %-11s %8s %7s  %s' % ('判据', '类别', '处置', '题数', '卷数', '说明'))
    print('-' * 96)
    summary = []
    for t, (cat, act, desc) in RULES.items():
        nq = len(tag_q.get(t, []))
        nr = len(tag_res.get(t, set()))
        summary.append((cat, t, act, nq, nr, desc))
        print('%-14s %-4s %-11s %8d %7d  %s' % (t, cat, act, nq, nr, desc))

    total_hit = sum(1 for t in RULES if t in tag_q)
    print('\n命中题数（去重前合计）：%d  |  有问题的判据：%d 条' %
          (sum(len(v) for v in tag_q.values()), total_hit))

    # ---- 明细 ----
    out1 = os.path.join(OUTDIR, '体检明细_%s.csv' % STAMP)
    with open(out1, 'w', encoding='utf-8-sig', newline='') as f:
        w = csv.writer(f)
        w.writerow(['判据', '类别', '处置', '题id', '卷id', 'seq', '学科', '年级', '卷名', '片段'])
        for t, (cat, act, _) in RULES.items():
            for qid, rid, seq, frag in tag_q.get(t, [])[:20000]:
                rr = res.get(rid)
                w.writerow([t, cat, act, qid, rid, seq, rr['subject'] if rr else '',
                            rr['grade'] if rr else '', (rr['name'] or '')[:50] if rr else '', frag])
    print('\n明细 ->', out1)

    out2 = os.path.join(OUTDIR, '体检汇总_%s.csv' % STAMP)
    with open(out2, 'w', encoding='utf-8-sig', newline='') as f:
        w = csv.writer(f)
        w.writerow(['类别', '判据', '处置', '命中题数', '涉及卷数', '说明'])
        w.writerows(summary)
    print('汇总 ->', out2)
    return summary


if __name__ == '__main__':
    main()

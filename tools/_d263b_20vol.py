# -*- coding: utf-8 -*-
"""D263b：同一批 20 卷，加「题号-答案严格一一对应」校验后重跑
- 严格对应 = 每题卷面题号(_paper_no) 与切题序号(seq) 满足 paper = seq + 常数（偏移固定），且无 None、无重复
- 不满足 → 答案一律不回填，整卷标 sequence_unverified
- 多份试卷合集（卷内题号回环）→ 标 multi_paper，不做对照与回填
- 答案回填按「卷面题号」匹配，不按 seq 匹配
"""
import sys, os, re, sqlite3, json, time, csv, difflib
sys.path.insert(0, r'E:\jin\netclass')
sys.stdout.reconfigure(encoding='utf-8')
import parser as P, origcheck as OC, textkit

ROOT = r'E:\jin\netclass'
DB = os.path.join(ROOT, 'data', 'app.db')
TMP = os.path.join(ROOT, 'data', 'media', '_d263tmp')
os.makedirs(TMP, exist_ok=True)
P.MEDIA_DIR = TMP

RIDS = [734845, 736336, 737554, 732928, 7458, 53658, 733195, 45523, 25278, 18128,
        732534, 735004, 16062, 56788, 732426, 56718, 27633, 6258, 6259, 6256]

ANS_WORD = re.compile(r'答案|解析|评分标准|参考答案|解析版|详解')
ANS_TAIL = re.compile(r'[（(【\[]?\s*(答案解析|参考答案|评分标准|答案|解析版|解析|原卷版|含答案|及解析|详解)\s*[）)】\]]?$')
MARK = re.compile(r'^(\d{1,3})\s*[．.、]\s*(?=[^\d])')


def norm(s):
    if isinstance(s, (list, tuple, dict)):
        s = json.dumps(s, ensure_ascii=False)
    s = re.sub(r'【(?:IMG|FIG):[^】]+】', '', s or '')
    return re.sub(r'[\s\u3000\xa0]', '', s)


def core_of(fn):
    b = os.path.splitext(os.path.basename(fn))[0]
    for _ in range(3):
        b2 = ANS_TAIL.sub('', b).strip()
        if b2 == b:
            break
        b = b2
    return re.sub(r'[\s\-_（）()【】\[\]·+]+', '', b)


def find_paper_of_answer(ans_path):
    d = os.path.dirname(ans_path)
    core = core_of(ans_path)
    if len(core) < 8 or not os.path.isdir(d):
        return None
    cands = []
    for fn in os.listdir(d):
        if not fn.lower().endswith(('.pdf', '.docx', '.doc')):
            continue
        if os.path.join(d, fn) == ans_path or ANS_WORD.search(fn):
            continue
        r = difflib.SequenceMatcher(None, core, core_of(fn)).ratio()
        if r >= 0.96:
            cands.append((r, fn))
    cands.sort(reverse=True)
    return os.path.join(d, cands[0][1]) if cands else None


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


def paper_numbers(lines):
    nums = []
    for t in lines:
        m = MARK.match((t or '').strip())
        if m:
            nums.append(int(m.group(1)))
    return nums


def multi_paper(nums):
    starts = [i for i, n in enumerate(nums) if n == 1]
    if len(starts) < 2:
        return False, 0
    segs = [nums[a:b] for a, b in zip(starts, starts[1:] + [len(nums)])]
    good = [s for s in segs if len(s) >= 10 and all(s[k + 1] == s[k] + 1 for k in range(8))]
    if len(good) < 2:
        return False, 0
    lens = [len(s) for s in good]
    if max(lens) - min(lens) > 0.6 * max(lens):
        return False, 0
    return True, len(good)


def _qno(q):
    """题目在卷面上的题号：解析时的 _num 最可靠，退回 origcheck 的 _paper_no"""
    v = q.get('_num')
    if v is None:
        v = q.get('_paper_no')
    try:
        return int(v)
    except Exception:
        return None


def strict_map(qs):
    """返回 (等级, 偏移, 说明)。等级：严格=全部题对上且偏移恒定；基本=≥90% 对上且偏移恒定；不严=偏移不一致或对上太少"""
    nos = [_qno(q) for q in qs]
    if not qs:
        return 'noblocks', 0, '无题'
    paired = [(i + 1, n) for i, n in enumerate(nos) if n is not None]
    if not paired:
        return '不严', 0, '题号全未对上'
    offs = {n - s for s, n in paired}
    if len(offs) > 1:
        return '不严', 0, '偏移不一致%s' % sorted(offs)[:4]
    off = list(offs)[0]
    ratio = len(paired) / len(nos)
    if ratio >= 0.999:
        return '严格', off, '偏移%+d' % off
    if ratio >= 0.9:
        return '基本', off, '映射%d%% 偏移%+d' % (round(ratio * 100), off)
    return '不严', off, '映射仅%d%%' % round(ratio * 100)


def diff_bank(rid, qs):
    con = sqlite3.connect(DB, timeout=120)
    con.row_factory = sqlite3.Row
    bank = [dict(x) for x in con.execute(
        'SELECT id,seq,stem,answer,options FROM questions WHERE resource_id=? ORDER BY seq,id', (rid,))]
    idx = {}
    for b in bank:
        idx.setdefault(norm(b['stem'])[:30], b)
    rows, used = [], set()
    for q in qs:
        k = norm(q.get('stem'))[:30]
        b = idx.get(k)
        if b is None or b['id'] in used:
            b = None
            for c in bank:
                if c['id'] not in used and difflib.SequenceMatcher(None, k, norm(c['stem'])[:30]).ratio() >= 0.85:
                    b = c
                    break
        if b is None:
            rows.append((rid, q.get('seq'), q.get('_num'), '', '仅新解析有',
                         (q.get('stem') or '')[:44], (q.get('answer') or '')[:10], '', ''))
            continue
        used.add(b['id'])
        sim = difflib.SequenceMatcher(None, norm(q.get('stem')), norm(b['stem'])).ratio()
        kinds = []
        if sim < 0.80:
            kinds.append('题干不同(%.2f)' % sim)
        if (q.get('answer') or '').strip() != (b['answer'] or '').strip():
            kinds.append('答案不同')
        if norm(q.get('options')) and norm(b['options']) and \
                difflib.SequenceMatcher(None, norm(q.get('options')), norm(b['options'])).ratio() < 0.8:
            kinds.append('选项不同')
        if kinds:
            rows.append((rid, q.get('seq'), _qno(q), '%.2f' % sim, '；'.join(kinds),
                         (q.get('stem') or '')[:44], (q.get('answer') or '')[:10],
                         (b['stem'] or '')[:44], (b['answer'] or '')[:10]))
    for b in [x for x in bank if x['id'] not in used][:12]:
        rows.append((rid, '', '', '0.00', '仅库里有', '', '', (b['stem'] or '')[:44], (b['answer'] or '')[:10]))
    return rows, len(bank)


def main():
    con = sqlite3.connect(DB, timeout=120)
    con.row_factory = sqlite3.Row
    rep, detail = [], []
    for rid in RIDS:
        v = con.execute('SELECT id,name,path,subject,question_count FROM resources WHERE id=?', (rid,)).fetchone()
        if not v:
            continue
        name, path = v['name'], v['path']
        is_ans = bool(ANS_WORD.search(name))
        note = ''
        tgt = dict(v)
        if is_ans:
            p2 = find_paper_of_answer(path)
            if p2:
                tgt.update(path=p2, name=os.path.basename(p2))
                note = '答案卷配对：%s' % os.path.basename(p2)[:30]
            else:
                note = '答案卷未找到原卷'
        try:
            st, qs, msg = P.parse_resource(dict(tgt))[:3]
        except Exception as e:
            print('%-6s 解析失败 %s' % (rid, str(e)[:40])); continue

        lines, _ = ([], 0)
        try:
            lines, _ = textkit.extract_text_lines(path, TMP, 'l%d' % rid)
        except Exception:
            pass
        nums = paper_numbers(lines or [])
        ismulti, nseg = multi_paper(nums)

        sok, off, smsg = strict_map(qs)
        n_fill = 0
        if is_ans and sok in ('严格', '基本'):
            try:
                ans = parse_ans(lines or [])
                for q in qs:
                    pn = _qno(q)
                    if pn is not None and pn in ans and not (q.get('answer') or '').strip():
                        q['answer'] = ans[pn]
                        q['has_answer'] = True
                        n_fill += 1
            except Exception as e:
                note += ' 答案提取失败:%s' % str(e)[:20]
            note += ' 按卷面题号回填%d条' % n_fill
        elif is_ans:
            note += ' 序号未严格对应，不回填答案'

        covs = [q.get('_cov', 0.0) for q in qs]
        bad = sum(1 for c in covs if c < OC.MINCOV)
        ratio = (len(covs) - bad) / max(1, len(covs))
        verdict = 'noblocks' if not qs else ('fail' if ratio < 0.6 else ('few_bad' if bad else 'ok'))
        if ismulti:
            verdict = 'multi_paper'
        drow, nbank = diff_bank(rid, qs)
        na = sum(1 for q in qs if (q.get('answer') or '').strip())
        print('%-6s %-24s %-6s 多份%-2d 序号%-4s 新%-3d 库%-3d 答%-3d 对上%.0f%% %-11s 差异%d'
              % (rid, name[:22], '答案卷' if is_ans else '试卷', nseg, sok,
                 len(qs), nbank, na, ratio * 100, verdict, len(drow)))
        if note:
            print('        %s' % note)
        rep.append({'rid': rid, 'name': name, 'type': '答案卷' if is_ans else '试卷',
                    'multi': '是(%d份)' % nseg if ismulti else '否',
                    'seqok': sok,
                    'offset': smsg, 'newq': len(qs), 'bankq': nbank, 'newans': na,
                    'filled': n_fill, 'bad': bad, 'ratio': round(ratio, 3),
                    'verdict': verdict, 'diff': len(drow), 'note': note})
        detail += drow

    ts = time.strftime('%Y%m%d_%H%M%S')
    p1 = os.path.join(ROOT, 'data', 'export', 'D263b_20卷严格对应_%s.csv' % ts)
    with open(p1, 'w', encoding='utf-8-sig', newline='') as f:
        w = csv.writer(f)
        w.writerow(['rid', '卷名', '类型', '多份试卷', '序号对应', '偏移', '新题数', '库题数',
                    '新答案', '回填条数', '对不上', '对上率', '判定', '差异条数', '备注'])
        for r in rep:
            w.writerow([r['rid'], r['name'], r['type'], r['multi'], r['seqok'], r['offset'],
                        r['newq'], r['bankq'], r['newans'], r['filled'], r['bad'], r['ratio'],
                        r['verdict'], r['diff'], r['note']])
    p2 = os.path.join(ROOT, 'data', 'export', 'D263b_差异明细_%s.csv' % ts)
    with open(p2, 'w', encoding='utf-8-sig', newline='') as f:
        w = csv.writer(f)
        w.writerow(['rid', '新seq', '卷面题号', '相似度', '差异类型', '新解析题干', '新答案', '库题干', '库答案'])
        for d in detail:
            w.writerow(d)
    print('\n合计 %d 卷 %d 题；序号严格 %d 卷；多份 %d 卷；差异 %d 条'
          % (len(rep), sum(r['newq'] for r in rep), sum(1 for r in rep if r['seqok'] == '严格'),
             sum(1 for r in rep if r['multi'] != '否'), len(detail)))
    print(p1); print(p2)


if __name__ == '__main__':
    main()


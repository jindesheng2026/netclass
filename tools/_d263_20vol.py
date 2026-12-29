# -*- coding: utf-8 -*-
"""D263：20 卷数学——重解析（含答案配对）+ 原卷对照 + 与库内已有题逐条对比
用法：python tools/_d263_20vol.py [--write-json]
不写库。输出：每卷报告 + 差异明细 CSV（由金老师决定哪些入库）。
"""
import sys, os, re, sqlite3, json, time, csv, difflib
sys.path.insert(0, r'E:\jin\netclass')
sys.stdout.reconfigure(encoding='utf-8')
import parser as P, origcheck as OC

ROOT = r'E:\jin\netclass'
DB = os.path.join(ROOT, 'data', 'app.db')
TMP = os.path.join(ROOT, 'data', 'media', '_d263tmp')
os.makedirs(TMP, exist_ok=True)
P.MEDIA_DIR = TMP

ANS_WORD = re.compile(r'答案|解析|评分标准|参考答案|解析版|详解')
ANS_TAIL = re.compile(r'[（(【\[]?\s*(答案解析|参考答案|评分标准|答案|解析版|解析|原卷版|含答案|及解析|详解)\s*[）)】\]]?$')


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
    """答案文件 → 同目录同核心名的试卷"""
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
        c2 = core_of(fn)
        r = difflib.SequenceMatcher(None, core, c2).ratio()
        if r >= 0.96:            # 严格：允许「原卷版/解析版」后缀差异，不允许年级/册次不同（一年级≠六年级）
            cands.append((r, fn))
    cands.sort(reverse=True)
    return os.path.join(d, cands[0][1]) if cands else None


def parse_ans_table(lines):
    """通用答案提取：表格（题号行+字母行）或行内 1.D 2.C"""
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
    # 解析版正文：按题号切块，块内找「【答案】A / 答案：A / 故选：A」
    cur = None
    for t in lines:
        t2 = (t or '').strip()
        m = re.match(r'^(?:【例）\s*)?(?:例)?(\d{1,3})\s*[．.、]', t2)
        if m:
            cur = int(m.group(1))
        if cur is None:
            continue
        a = re.search(r'【答案】\s*([A-D])|答案\s*[：:]\s*([A-D])|故选[：: ]?\s*([A-D])', t2)
        if a:
            v = (a.group(1) or a.group(2) or a.group(3)).upper()
            ans.setdefault(cur, v)
    return ans


def diff_bank(rid, new_qs):
    """与库内已有题逐条对比"""
    con = sqlite3.connect(DB, timeout=120)
    con.row_factory = sqlite3.Row
    bank = [dict(x) for x in con.execute(
        'SELECT id,seq,stem,answer,options,has_answer FROM questions WHERE resource_id=? ORDER BY seq,id', (rid,))]
    idx = {}
    for b in bank:
        idx.setdefault(norm(b['stem'])[:30], b)
    rows, used = [], set()
    for q in new_qs:
        k = norm(q.get('stem'))[:30]
        b = idx.get(k)
        if b is None or b['id'] in used:
            b = None
            for cand in bank:
                if cand['id'] in used:
                    continue
                if difflib.SequenceMatcher(None, k, norm(cand['stem'])[:30]).ratio() >= 0.85:
                    b = cand
                    break
        if b is None:
            rows.append((rid, q.get('seq'), '', '1.00', '仅新解析有', (q.get('stem') or '')[:46],
                         (q.get('answer') or '')[:12], '', ''))
            continue
        used.add(b['id'])
        sim = difflib.SequenceMatcher(None, norm(q.get('stem')), norm(b['stem'])).ratio()
        kinds = []
        if sim < 0.80:
            kinds.append('题干不同(%.2f)' % sim)
        if (q.get('answer') or '').strip() != (b['answer'] or '').strip():
            kinds.append('答案不同')
        if norm(q.get('options') or '') and norm(b['options'] or '') and \
                difflib.SequenceMatcher(None, norm(q.get('options')), norm(b['options'])).ratio() < 0.8:
            kinds.append('选项不同')
        if not kinds:
            continue
        rows.append((rid, q.get('seq'), b['id'], '%.2f' % sim, '；'.join(kinds),
                     (q.get('stem') or '')[:46], (q.get('answer') or '')[:12],
                     (b['stem'] or '')[:46], (b['answer'] or '')[:12]))
    only_bank = [b for b in bank if b['id'] not in used]
    for b in only_bank[:12]:
        rows.append((rid, '', b['id'], '0.00', '仅库里有', '', '', (b['stem'] or '')[:46], (b['answer'] or '')[:12]))
    return rows, len(bank)


def pick_volumes(con, n_plain=8, n_spec=5, n_ans=4, n_multi=3):
    def q(where, cnt):
        return con.execute("""SELECT id,name,path,subject,question_count FROM resources
                              WHERE subject LIKE '%%数学%%' AND path LIKE '%%.pdf' AND question_count BETWEEN 12 AND 120
                                AND parse_status IN ('parsed','noanswer') AND %s
                              ORDER BY RANDOM() LIMIT %d""" % (where, cnt)).fetchall()
    out = []
    out += q("name NOT LIKE '%答案%' AND name NOT LIKE '%解析%' AND name NOT LIKE '%评分%'", n_plain)
    out += q("(name LIKE '%专项%' OR name LIKE '%考点训练%' OR name LIKE '%专题%')", n_spec)
    out += q("(name LIKE '%答案%' OR name LIKE '%解析%' OR name LIKE '%评分标准%')", n_ans)
    out += q("(name LIKE '%合集%' OR name LIKE '%汇编%' OR name LIKE '%多套%' OR name LIKE '%20套%')", n_multi)
    return out


def main():
    con = sqlite3.connect(DB, timeout=120)
    con.row_factory = sqlite3.Row
    vols = pick_volumes(con)
    print('选中 %d 卷' % len(vols))
    rep, diffrows = [], []
    for v in vols:
        rid, name, path = v['id'], v['name'], v['path']
        is_ans = bool(ANS_WORD.search(name))
        note = ''
        if is_ans:
            p2 = find_paper_of_answer(path)
            note = '答案卷→配对 %s' % (os.path.basename(p2)[:34] if p2 else '未找到试卷')
            src = dict(v)
            if p2:
                src = dict(src); src['path'] = p2; src['name'] = os.path.basename(p2)
            st, qs, msg = P.parse_resource(dict(src))[:3]
            if p2:
                try:
                    import textkit
                    lines, _ = textkit.extract_text_lines(path, TMP, 'a%d' % rid)
                    ans = parse_ans_table(lines)
                    n_at = 0
                    for x in qs:
                        if int(x.get('seq') or 0) in ans and not (x.get('answer') or '').strip():
                            x['answer'] = ans[int(x['seq'])]
                            x['has_answer'] = True
                            n_at += 1
                    note += '，按题号回填 %d 条' % n_at
                except Exception as e:
                    note += '，答案提取失败 %s' % str(e)[:30]
        else:
            st, qs, msg = P.parse_resource(dict(v))[:3]
            if not any((x.get('answer') or '').strip() for x in qs):
                p3 = find_paper_of_answer(path + '答案')  # 常见命名：<卷名>答案.pdf
                note = '卷内无答案，同目录答案件 %s' % (os.path.basename(p3)[:30] if p3 else '未找到')
        covs = [x.get('_cov', 0.0) for x in qs]
        bad = sum(1 for c in covs if c < OC.MINCOV)
        ratio = (len(covs) - bad) / max(1, len(covs))
        verdict = 'noblocks' if not qs else ('fail' if ratio < 0.6 else ('few_bad' if bad else 'ok'))
        drow, nbank = diff_bank(rid, qs)
        na = sum(1 for x in qs if (x.get('answer') or '').strip())
        print('%-6s %-30s 类型%-12s 新%-3d 库%-3d 答%-3d 对上%.0f%% %-8s 差异%d'
              % (rid, name[:28], ('答案卷' if is_ans else '试卷'), len(qs), nbank, na,
                 ratio * 100, verdict, len(drow)))
        if note:
            print('        %s' % note)
        rep.append({'rid': rid, 'name': name, 'type': '答案卷' if is_ans else '试卷', 'newq': len(qs),
                    'bankq': nbank, 'newans': na, 'bad': bad, 'ratio': round(ratio, 3),
                    'verdict': verdict, 'diff': len(drow), 'note': note, 'status': st, 'msg': msg[:60]})
        diffrows += drow

    ts = time.strftime('%Y%m%d_%H%M%S')
    p1 = os.path.join(ROOT, 'data', 'export', 'D263_20卷报告_%s.csv' % ts)
    with open(p1, 'w', encoding='utf-8-sig', newline='') as f:
        w = csv.writer(f)
        w.writerow(['rid', '卷名', '类型', '新题数', '库题数', '新答案', '对不上', '对上率', '判定', '差异条数', '备注'])
        for r in rep:
            w.writerow([r['rid'], r['name'], r['type'], r['newq'], r['bankq'], r['newans'],
                        r['bad'], r['ratio'], r['verdict'], r['diff'], r['note']])
    p2 = os.path.join(ROOT, 'data', 'export', 'D263_差异明细_%s.csv' % ts)
    with open(p2, 'w', encoding='utf-8-sig', newline='') as f:
        w = csv.writer(f)
        w.writerow(['rid', '新seq', '库qid', '相似度', '差异类型', '新解析题干', '新答案', '库题干', '库答案'])
        for d in diffrows:
            w.writerow(d)
    json.dump(rep, open(os.path.join(ROOT, 'data', 'export', 'D263_报告_%s.json' % ts), 'w', encoding='utf-8'),
              ensure_ascii=False, indent=1)
    tot = sum(r['newq'] for r in rep)
    print('\n合计 %d 卷 %d 题；判定 ok%d/few_bad%d/fail%d/noblocks%d；差异 %d 条'
          % (len(rep), tot, sum(1 for r in rep if r['verdict'] == 'ok'),
             sum(1 for r in rep if r['verdict'] == 'few_bad'),
             sum(1 for r in rep if r['verdict'] == 'fail'),
             sum(1 for r in rep if r['verdict'] == 'noblocks'), len(diffrows)))
    print(p1); print(p2)


if __name__ == '__main__':
    main()

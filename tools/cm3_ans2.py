# -*- coding: utf-8 -*-
"""cm3_ans2.py —— 初中数学「可救卷」答案区重定位 + 按题号/顺序回填

背景（2026-12-12 摸底）：初中数学在池无答案 134,965 题，其中 110,557 题（81.9%）
所在卷子 answer_count>0，答案原文就在卷内，但没能挂到题上。抽检两类病因：
  A) 解析版卷：题目区 + 卷末「答案解析」重复题目。答案区按「考点一/考点二…」分段
     重新从 1 编号，与题库连续 seq 对不上 → 只能按顺序对齐。
  B) 答案区起点误判：题干里出现「答案」二字就把起点定在正文，整卷答案全丢。

本工具独立于 parser.py，不修改解析主流程：
  1) 答案区定位：取「标题 + 后面 40 行内至少 3 个题号行」的**最后一个**候选；
  2) 规整：复用 parser 的 _norm_ans_head / _spread_inline_nums（"1答案：C"、一行多答案）；
  3) 切块：NUM_LINE 切题号块，块内取 【答案】/答案：/字母/解答文本；
  4) 对齐：题号不重复且数量够 → 按题号；否则 → 按顺序（第 k 块对第 k 题）；
  5) 校验：答案不得为空/等于题干/超长；有已填答案的卷先算一致率，低于阈值不写库。

用法:
  python tools\\cm3_ans2.py --rid 743348         单卷体检（打印判定与样例）
  python tools\\cm3_ans2.py --agree 30           只在已有答案上验一致率，不写库
  python tools\\cm3_ans2.py --apply --workers 14  正式回填（备份 + q_review_log）
"""
import argparse
import datetime
import io
import json
import os
import re
import sqlite3
import sys
import time

ROOT = r'E:\jin\netclass'
sys.path.insert(0, ROOT)
os.chdir(ROOT)

DB = os.path.join(ROOT, 'data', 'app.db')
LOG = os.path.join(ROOT, 'data', 'export', 'cm3_ans2_%s.log' % time.strftime('%Y%m%d'))
G = "r.subject='数学' AND r.grade IN ('七年级','八年级','九年级')"
STRICT = False

LETTER = re.compile(r'^[（(]?\s*([A-D])\s*[）)]?\s*[.．、]')
ANSWER_TAG = re.compile(r'【\s*(?:答案|答)\s*】|答案\s*[:：]')
CUT_TAG = re.compile(r'【\s*(?:分析|解析|详解|解答|点睛|点评|考点|思路)\s*】')
SIG = re.compile(r'故答案为|答案为|故选|故选：|答案[:：]')


SUP = str.maketrans({'⁰': '0', '¹': '1', '²': '2', '³': '3', '⁴': '4', '⁵': '5',
                     '⁶': '6', '⁷': '7', '⁸': '8', '⁹': '9', '⁺': '+', '⁻': '-', 'ⁿ': 'n'})


def _cmpkey(s):
    """一致率比对用的归一化：上标转普通数字、去空白与标点"""
    s = (s or '').translate(SUP)
    return re.sub(r'[\s，。、；：,.;:（）()【】\[\]．.…·"“”\'‘’]', '', s)


def _txt(s):
    return re.sub(r'\s+', '', s or '')


def find_zone(lines):
    """定位答案区起点；返回 (idx, how) 或 (None, reason)"""
    import parser as P
    n = len(lines)
    cands = []
    for i, ln in enumerate(lines):
        if i < 3 or i <= n * 0.12:
            continue
        if P.ANS_HEAD.match(ln or ''):
            cnt = sum(1 for t in lines[i + 1:i + 41] if P.NUM_LINE.match(t or ''))
            if cnt >= 3:
                cands.append(i)
    if cands:
        return cands[-1], 'head_last'
    # 没有标题：靠「题号 + 紧跟【答案】」成串
    marks = [i for i, ln in enumerate(lines)
             if P.NUM_LINE.match(ln or '') and (P.NUM_LINE.match(ln).group(2).strip().startswith('【答案】')
                                                or P.NUM_LINE.match(ln).group(2).strip().startswith('【解析】'))]
    if len(marks) >= 3:
        return marks[0], 'marks'
    return None, 'no_zone'


def inline_blocks(lines):
    """无独立答案区时：整篇按「递增题号行」切块（题目+【答案】在同一块内）"""
    import parser as P
    blocks = []
    cur, buf, last = None, [], 0
    for ln in lines:
        m = P.NUM_LINE.match(ln or '')
        if m:
            num = int(m.group(1))
            newseg = (num > last and num - last <= 3) or (num <= 3 and last >= 3 and len(''.join(buf)) > 300)
            if newseg:
                if cur is not None and buf:
                    blocks.append((cur, '\n'.join(buf)))
                cur, buf, last = num, [m.group(2)], num
                continue
        if cur is not None and len(''.join(buf)) < 1200:
            buf.append(ln or '')
    if cur is not None and buf:
        blocks.append((cur, '\n'.join(buf)))
    return blocks


TAG_STOP = re.compile(r'【\s*(?:分析|详解|点睛|解\s*析|点睛|考点|点评)\s*】')


def tag_answers(lines):
    """内联解析版：每个【答案】标签按「向上最近的题号」归属，取标签后到下一个标签/解析标签为止 → {seq: 答案文本}"""
    import parser as P
    out = {}
    idxs = [i for i, l in enumerate(lines) if ANSWER_TAG.search(l or '')]
    for k, i in enumerate(idxs):
        seq = None
        for j in range(i, max(-1, i - 80), -1):
            m = P.NUM_LINE.match(lines[j] or '')
            if m and m.group(1).isdigit():
                seq = int(m.group(1))
                break
        if not seq or seq in out:
            continue
        end = idxs[k + 1] if k + 1 < len(idxs) else len(lines)
        buf = []
        first = ANSWER_TAG.split(lines[i] or '', 1)[-1]
        buf.append(first)
        for t in lines[i + 1:min(end, i + 12)]:
            if TAG_STOP.search(t or ''):
                break
            buf.append(t or '')
            if len(''.join(buf)) > 400:
                break
        txt = '\n'.join(buf)
        txt = TAG_STOP.split(txt)[0]
        txt = re.sub(r'\s*\n\s*', ' ', txt).strip()
        if txt:
            out[seq] = txt[:300]
    return out


def answer_blocks(lines, start):
    """答案区 → 有序 [(题号, 块文本)]

    题号必须是**递增**的才算新块：答案里的小问「2．……」「3．……」会被 NUM_LINE 误认成
    题号，不设递增闸就会凭空多出块、整卷错位一位（rid=743348 实测一致率 0/62）。
    分段卷（考点一 1..10、考点二 又从 1 起）：当前块已有长度 >80 且遇到 1..3 的小号，
    判为新段起点，保留块序，最后按顺序对齐。
    """
    import parser as P
    zone = P._spread_inline_nums(P._norm_ans_head([t for t in lines[start:] if t and t.strip()]))
    blocks = []
    cur, buf = None, []
    last = 0
    for ln in zone:
        m = P.NUM_LINE.match(ln)
        if m:
            num = int(m.group(1))
            curlen = len(''.join(buf))
            newseg = (num > last and num - last <= 3) or (num <= 3 and last >= 3 and curlen > 80)
            if newseg:
                if cur is not None and buf:
                    blocks.append((cur, '\n'.join(buf)))
                cur, buf = num, [m.group(2)]
                last = num
                continue
        if cur is not None and len(''.join(buf)) < 600:
            buf.append(ln)
    if cur is not None and buf:
        blocks.append((cur, '\n'.join(buf)))
    return blocks


def pick_answer(text, qtype, stem):
    """从答案块里取出答案正文；取不到返回 None"""
    if not text:
        return None
    body = text
    m = ANSWER_TAG.search(body)
    if m:
        body = body[m.end():]
    body = CUT_TAG.split(body)[0]
    body = body.lstrip('】]）)。，、；:： \t\n')
    body = body.strip()
    if not body:
        return None
    # 尾巴里还是题干自带的选项（A．… B．… C．…）→ 这不是答案，题目的答案在后面或根本没有
    if len(re.findall(r'(?:^|[\s\n])[A-D]\s*[．.、]', body[:260])) >= 2:
        return None
    if qtype == 'choice':
        lm = LETTER.match(body)
        if lm:
            return lm.group(1)
        # 「故选 B」这类
        m2 = re.search(r'故选\s*[:：]?\s*([A-D])', body)
        if m2:
            return m2.group(1)
        if len(_txt(body)) <= 6 and re.match(r'^[A-D]{1,4}$', _txt(body)):
            return _txt(body)
        return None
    body = re.sub(r'\s*\n\s*', ' ', body).strip()
    body = body[:300]
    if len(_txt(body)) < 1:
        return None
    # 明显把题干又抄了一遍
    if stem and _txt(body)[:20] and _txt(body)[:20] in _txt(stem)[:60]:
        return None
    if not (SIG.search(body) or re.search(r'[0-9A-Za-z＝=<>≤≥°√^]', body) or len(_txt(body)) >= 6):
        return None
    return body


def confident(ans, qtype):
    """高置信答案：选择题必须是单个字母；填空/解答必须短（≤20 字）、含数字或等号、不含"见解析"式散文"""
    if not ans:
        return False
    key = _cmpkey(ans)
    if qtype == 'choice':
        return bool(re.fullmatch(r'[A-D]{1,2}', key))
    if not (1 <= len(key) <= 20):
        return False
    if re.search(r'见解析|证明|略|相同|无法确定|分析|因为|所以|题意|综上|页', ans):
        return False
    if ans.lstrip().startswith('【IMG:'):        # 答案本身是图片 → 当没答案
        return False
    if key.count('=') > 2:
        return False
    return bool(re.search(r'[0-9A-Za-zπ°]', key)) or key in ('对', '错', '正确', '错误')


def _nz(s):
    return re.sub(r'\s+', '', s or '')


def lcp_len(a, b):
    n = min(len(a), len(b))
    i = 0
    while i < n and a[i] == b[i]:
        i += 1
    return i


def _raw_index(block_text, norm_idx):
    """归一化（去空白）下标 → 原文下标"""
    cnt = 0
    for i, ch in enumerate(block_text):
        if ch.isspace():
            continue
        cnt += 1
        if cnt >= norm_idx:
            return i + 1
    return len(block_text)


def tail_after_stem(block_text, stem):
    """解析版块 = 题号 + 题干 + 答案。定位题干结尾（取题干末 30 字在块内的位置），切出答案"""
    b, s = _nz(block_text), _nz(stem)
    if not s:
        return block_text
    anchor = s[-30:] if len(s) >= 30 else s
    pos = b.find(anchor)
    if pos >= 0:
        cut = _raw_index(block_text, pos + len(anchor))
        rest = block_text[cut:]
        if s[:20] in _nz(rest):          # 切在题干内部了 → 用最后一次出现
            p2 = b.rfind(anchor)
            if p2 > pos:
                rest = block_text[_raw_index(block_text, p2 + len(anchor)):]
        return rest
    k = lcp_len(b, s)
    if k >= max(12, int(len(s) * 0.6)):
        return block_text[_raw_index(block_text, k):]
    return block_text


def align_by_stem(blocks, questions, min_cov=0.70):
    """把每道题按「题干字符覆盖率」配到答案块上；返回 {seq: (题号, 块文本)}

    必须一对一：同一块只能配一道题（否则相邻几题会共用一块，答案串题）。
    先算全部候选分，再按分数从高到低贪心占位。
    """
    bsets = [set(_nz(t)) for _n, t in blocks]
    btxts = [_nz(t) for _n, t in blocks]
    cands = []
    for q in questions:
        st = _nz(q['stem'] or '')
        if len(st) < 10:
            continue
        want = set(st)
        if not want:
            continue
        head = st[:20] if len(st) >= 20 else ''
        for i, bs in enumerate(bsets):
            if not bs:
                continue
            cov = len(want & bs) / len(want)
            if cov < min_cov:
                continue
            # 硬闸：题干开头 20 字必须在块里，否则纯字符集重合（数学里全是数字/符号）会乱配
            if head and head not in btxts[i] and cov < 0.95:
                continue
            cands.append((cov, q['seq'], i))
    cands.sort(reverse=True)
    out, usedb, usedq = {}, set(), set()
    for cov, seq, i in cands:
        if seq in usedq or i in usedb:
            continue
        out[seq] = (blocks[i][0], blocks[i][1])
        usedq.add(seq)
        usedb.add(i)
    return out, len(out)


def plan_for_rid(con, rid):
    """返回 (verdict, fills[(qid, seq, answer)], info)"""
    import textkit
    r = con.execute('SELECT path,name FROM resources WHERE id=?', (rid,)).fetchone()
    if not r or not r['path'] or not os.path.exists(r['path']):
        return None, [], {'why': 'no_file'}
    qs = con.execute('SELECT id,seq,qtype,stem,answer,has_answer FROM questions '
                     'WHERE resource_id=? AND pickable=1 ORDER BY seq,id', (rid,)).fetchall()
    if not qs:
        return None, [], {'why': 'no_q'}
    try:
        lines, _ = textkit.extract_text_lines(r['path'], None, 'ans2')
    except Exception as e:
        return None, [], {'why': 'read_err:%s' % str(e)[:40]}
    zi, how = find_zone(lines)
    if zi is None:
        # 无独立答案区 → 逐题内联解析版（【答案】紧跟题号）：整篇按题号切块，靠题干配块+尾部切答案
        blocks = inline_blocks(lines)
        how = 'inline'
    else:
        blocks = answer_blocks(lines, zi)
    if not blocks:
        return None, [], {'why': 'no_blocks'}

    # 一档：按题干内容配块（解析版最可靠，不受题号错位/分段重编号影响）
    stemmap, nhit = align_by_stem(blocks, qs)
    nums = [b[0] for b in blocks]
    nummap = dict(blocks)
    mode = 'by_stem'
    if nhit < len(qs) * 0.5:
        # 二档：题号不重复 → 按题号；否则按顺序
        if len(set(nums)) == len(nums) and max(nums) >= len(qs) * 0.7:
            mode = 'by_num'
        elif abs(len(blocks) - len(qs)) <= max(3, len(qs) * 0.25):
            mode = 'by_seq'
        else:
            mode = 'by_num'

    fills, agree, known = [], 0, 0
    tagmap = tag_answers(lines) if how == 'inline' else {}
    miss = {'nob': 0, 'empty': 0, 'head': 0}
    for i, q in enumerate(qs):
        btext = None
        tagsrc = False
        if tagmap and q['seq'] in tagmap:      # 内联解析版：题号→【答案】最可靠，优先
            btext = tagmap[q['seq']]
            tagsrc = True
        elif mode == 'by_stem':
            got = stemmap.get(q['seq'])
            if got:
                btext = tail_after_stem(got[1], q['stem'])
        if btext is None:
            if mode == 'by_seq':
                btext = blocks[i][1] if i < len(blocks) else None
            else:
                btext = nummap.get(q['seq'])
        if btext is None and mode == 'by_stem':
            # 覆盖率不够的漏网题：按「题干开头 15 字」在块里找一次
            h15 = _nz(q['stem'] or '')[:15]
            if len(h15) >= 10:
                for _n, _t in blocks:
                    if h15 in _nz(_t):
                        btext = _t
                        break
        if not btext:
            miss['nob'] += 1
            continue
        ans = pick_answer(btext, q['qtype'], None if tagsrc else (q['stem'] if mode != 'by_stem' else ''))
        if not ans:
            miss['empty'] += 1
            continue
        # 切题干失败的自检：答案里还带着题干开头 → 放弃这条
        head20 = _nz(q['stem'] or '')[:20]
        if mode == 'by_stem' and not tagsrc and head20 and head20 in _nz(ans):
            miss['head'] += 1
            continue
        if q['has_answer']:
            known += 1
            if _cmpkey(ans)[:12] == _cmpkey(q['answer'])[:12]:
                agree += 1
            continue
        if STRICT and not confident(ans, q['qtype']):
            miss['weak'] = miss.get('weak', 0) + 1
            continue
        fills.append((q['id'], q['seq'], ans))
    return mode, fills, {'why': 'ok', 'blocks': len(blocks), 'nq': len(qs),
                         'known': known, 'agree': agree, 'zone': zi, 'how': how, 'stemmap': nhit, 'miss': miss}


def _work(rid):
    """多进程 worker（模块级，Windows spawn 才能 pickle）"""
    c = sqlite3.connect('file:%s?mode=ro' % DB, uri=True)
    c.row_factory = sqlite3.Row
    try:
        mode, fills, info = plan_for_rid(c, rid)
    finally:
        c.close()
    return rid, mode, fills, info


def _init_worker(strict):
    global STRICT
    STRICT = bool(strict)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--rid', type=int)
    ap.add_argument('--agree', type=int, default=0)
    ap.add_argument('--limit', type=int, default=0)
    ap.add_argument('--apply', action='store_true')
    ap.add_argument('--workers', type=int, default=14)
    ap.add_argument('--strict', action='store_true', help='只回填高置信答案（选择题单字母、填空/解答 ≤20 字且含数字）')
    a = ap.parse_args()
    global STRICT
    STRICT = a.strict
    con = sqlite3.connect('file:%s?mode=ro' % DB, uri=True)
    con.row_factory = sqlite3.Row

    if a.rid:
        mode, fills, info = plan_for_rid(con, a.rid)
        print(json.dumps(info, ensure_ascii=False))
        print('模式', mode, '可回填', len(fills))
        for f in fills[:12]:
            print('  seq', f[1], '->', f[2][:60].replace('\n', ' '))
        return

    rids = [x[0] for x in con.execute("""
        SELECT DISTINCT q.resource_id FROM questions q JOIN resources r ON r.id=q.resource_id
        WHERE """ + G + """ AND q.pickable=1 AND q.has_answer=0 AND COALESCE(r.answer_count,0)>0
        ORDER BY q.resource_id""")]
    if a.limit:
        rids = rids[:a.limit]
    print(u'可救卷 %d 份' % len(rids), flush=True)

    if a.agree:
        import random
        random.seed(7)
        sample = random.sample(rids, min(a.agree, len(rids)))
        tk = ta = 0
        plans = 0
        for rid in sample:
            mode, fills, info = plan_for_rid(con, rid)
            if info.get('why') != 'ok':
                continue
            plans += 1
            tk += info['known']
            ta += info['agree']
        print(u'抽 %d 卷 → 可用 %d 卷；已知答案 %d 条，重抽一致 %d 条（%.1f%%）'
              % (len(sample), plans, tk, ta, 100.0 * ta / max(tk, 1)))
        return

    # 正式回填
    import multiprocessing as mp

    now = datetime.datetime.now().isoformat(timespec='seconds')
    bak = '_cm3ans2_bak_%s' % datetime.date.today().strftime('%Y%m%d')
    w = sqlite3.connect(DB, timeout=180)
    w.execute('CREATE TABLE IF NOT EXISTS %s(qid INTEGER PRIMARY KEY, rid INT, payload TEXT, at TEXT)' % bak)
    w.commit()
    t0 = time.time()
    nv = nfill = 0
    f = io.open(LOG, 'a', encoding='utf-8')
    with mp.Pool(a.workers, initializer=_init_worker, initargs=(a.strict,)) as pool:
        for k, (rid, mode, fills, info) in enumerate(pool.imap_unordered(_work, rids), 1):
            # 卷级闸：有已知答案但一致率 < 50%（高置信模式放宽到 40%）→ 整卷不写
            gate = 0.40 if a.strict else 0.50
            if info.get('why') == 'ok' and info['known'] >= 3 and info['agree'] < info['known'] * gate:
                f.write(u'[skip] 卷%d 一致率 %d/%d\n' % (rid, info['agree'], info['known']))
            else:
                for qid, seq, ans in fills:
                    w.execute('INSERT OR REPLACE INTO %s(qid,rid,payload,at) VALUES(?,?,?,?)' % bak,
                              (qid, rid, json.dumps({'ans': ans}, ensure_ascii=False), now))
                    w.execute('UPDATE questions SET answer=?, has_answer=1 WHERE id=?', (ans, qid))
                    w.execute('INSERT INTO q_review_log(qid,rid,code,action,detail,uid,at) VALUES(?,?,?,?,?,?,?)',
                              (qid, rid, 'CM3ANS2', 'ans_fill', ans[:60], 2, now))
                nfill += len(fills)
            nv += 1
            if k % 50 == 0:
                w.commit()
                msg = u'  %d/%d 卷%d 累计补 %d | %.0fs' % (k, len(rids), rid, nfill, time.time() - t0)
                print(msg, flush=True)
                f.write(msg + '\n')
    w.commit()
    w.close()
    f.close()
    print(u'\n汇总：卷 %d，补答案 %d，用时 %.1f 分' % (nv, nfill, (time.time() - t0) / 60), flush=True)


if __name__ == '__main__':
    main()
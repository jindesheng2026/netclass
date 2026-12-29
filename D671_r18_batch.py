#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""D671：全库 R18 `formula_blank` 公式塌陷批量治理（沿用 D670 口径）。

口径（与 D670_2158962.py 一致）：
  1) 只用「已核实的正确文本」重建，不猜公式：库内同指纹干净副本 > 已核验公式图词典
     > 文本层唯一可确定的「分子行/分母行」配对；三者都不满足的一律不动。
  2) 分式一律写成 mathfmt 能渲染的 (A)/(B)；答案字段一律不动（判分走 normalize）。
  3) 每题落盘前预跑 qa.r18_formula_blank + qa.check_q，确认没有新命中；
     其余字段（options/images/points/score/pickable/answer…）逐字段比对不得变化。
  4) 整行备份 JSONL + q_review_log + 清掉该题已修的 formula_blank 巡检 flag。
  5) 默认 dry-run，--apply 才落盘；可 --limit / --rids 分批。

用法：
  python D671_r18_batch.py --scan                 只做分级清单（不写库，输出 CSV）
  python D671_r18_batch.py                       dry-run：打印本批计划与样本
  python D671_r18_batch.py --apply               落盘本批
  python D671_r18_batch.py --apply --limit 500   只处理前 500 条（分批用）
"""
import argparse
import collections
import csv
import datetime
import json
import os
import re
import sqlite3
import sys

ROOT = 'E:/jin/netclass'
sys.path.insert(0, ROOT)
import config  # noqa: E402
import qa  # noqa: E402

DB = config.DB_PATH
EXPORT = os.path.join(ROOT, 'data', 'export')
BACKUP = os.path.join(ROOT, 'data', 'backup')
IDX_PATH = os.path.join(ROOT, 'data', 'formula_md5_index.json')
MAP_PATH = os.path.join(ROOT, 'data', 'formula_latex_map.json')
FLAG = 'formula_blank'
SOURCE = 'D667-PATROL'

# ---------- 判据与字符集 ----------
EQ_BLANK = re.compile(r'[＝=]\s*([，,；;])')
SAFE_LINE = re.compile(r'^[\s0-9A-Za-z+\-−－×÷=＝/()（）\[\].²³⁴⁰¹⁵⁶⁷⁸⁹√π∠△°%′_₁₂₃₄₅₆₇₈₉:：]+$')
TOKEN = re.compile(r'^[\s0-9A-Za-z+\-−－×÷/().²³√π∠△°%′_₁₂₃₄₅₆₇₈₉]{1,24}$')
CN = re.compile(r'[\u4e00-\u9fff]')
IMG_RE = re.compile(r'【IMG:([^】]+)】')
EQ_CLOSE = re.compile(r'[＝=]\s*[）)]')


def math_line(s):
    return bool(s.strip()) and not CN.search(s) and '【' not in s and SAFE_LINE.fullmatch(s.strip() or 'x')


def tokens(s):
    return [x for x in re.split(r'\s+', s.strip()) if x]


def scatter(s):
    """孤立符号/字母行占比：PDF 公式被拍成散行时该值很高。"""
    lines = [l.strip() for l in (s or '').split('\n') if l.strip()]
    if not lines:
        return 0.0
    frag = sum(1 for l in lines if len(l) <= 3 and not CN.search(l))
    return frag / len(lines)


def text_rebuild(s):
    """文本层唯一可确定形态：等号空位唯一，上下各一条纯数学孤行且 token 数配对。

    等号行按 [＝=] 切成 K+1 个「槽」，N 个分数必须与槽位严格对齐：
      · N == 1 且 K == 1：单空位，直接在等号后填一个分数（v＝(s)/(t)，）
      · N == K+1：等式链，第 i 个分数落在第 i 个槽末尾，槽之间保留原等号
    中间槽有实义内容（如「t＝ 2 时」）一律放弃，不猜语义。
    返回 (新文本, 说明) 或 (None, 原因)。
    """
    hits = list(EQ_BLANK.finditer(s))
    if len(hits) != 1:
        return None, '空位数=%d' % len(hits)
    m = hits[0]
    lines = s.split('\n')
    pos, li = 0, -1
    for k, ln in enumerate(lines):
        if pos + len(ln) >= m.start():
            li = k
            break
        pos += len(ln) + 1
    if li <= 0 or li + 1 >= len(lines):
        return None, '无上下行'
    prev, cur, nxt = lines[li - 1].strip(), lines[li], lines[li + 1].strip()
    if not (math_line(prev) and math_line(nxt)):
        return None, '上下行非数学孤行'
    ns, ds = tokens(prev), tokens(nxt)
    if not ns or len(ns) != len(ds) or len(ns) > 4:
        return None, 'token 不配对'
    if not all(TOKEN.fullmatch(x) for x in ns + ds):
        return None, 'token 含不安全字符'
    # 「x +1」被空格切开成两个 token 时，「+1」其实是表达式的一段，
    # 拿它当分子分母会生成 (+1)/(+1) 这种假分数，一律放弃
    if any(re.match(r'^[+×÷/]|[+×÷/]$', x) for x in ns + ds):
        return None, 'token 以运算符起止'
    if not any(re.search(r'[0-9A-Za-z]', x) for x in ns + ds):
        return None, '无实义 token'
    fracs = ['(%s)/(%s)' % (n, d) for n, d in zip(ns, ds)]
    parts = re.split(r'([＝=])', cur)
    segs, eqs = parts[0::2], parts[1::2]
    K, N = len(eqs), len(fracs)
    if N == 1 and K == 1:
        off, end = m.start() - pos, m.end() - pos
        newcur = cur[:off] + cur[off] + fracs[0] + m.group(1) + cur[end:]
    elif N == K + 1 and all(not re.sub(r'[\s，,；;]', '', x) for x in segs[1:-1]):
        # 中间槽必须全空（纯等号链），否则无法确认分数对应关系
        # 首槽尾部只允许中文/运算符/空白：以字母数字结尾时追加分数会粘成
        # 「DOBC(S)/(S)」「x(16)/(23)」，语义不确定，一律放弃
        tail = segs[0].rstrip()[-1:]
        if tail and not (CN.fullmatch(tail) or tail in '＝=+＋-−－×÷·/<>≥≤(（:：∴∵'):
            return None, '首槽尾部是实义字符 %r' % tail
        newsegs = [segs[i].rstrip() + fracs[i] for i in range(N - 1)]
        newsegs.append(fracs[-1] + segs[-1].lstrip())
        newcur = ''.join(newsegs[i] + (eqs[i] if i < K else '') for i in range(N))
    else:
        return None, '槽位不匹配 N=%d K=%d' % (N, K)
    if EQ_BLANK.search(newcur):
        return None, '重建后仍有空位'
    out = lines[:]
    out[li] = newcur
    del out[li + 1]
    del out[li - 1]
    return '\n'.join(out), '%s / %s -> %s' % (prev, nxt, ' '.join(fracs))


# ---------- 载入 ----------
def load(conn):
    bad_ids = {r[0] for r in conn.execute(
        "SELECT qid FROM quality_flags WHERE flag=? AND active=1", (FLAG,))}
    fps = collections.defaultdict(lambda: {'bad': [], 'good': []})
    for r in conn.execute('SELECT qid,fp FROM question_fp'):
        fps[r['fp']]['bad' if r['qid'] in bad_ids else 'good'].append(r['qid'])
    need = set(bad_ids)
    for g in fps.values():
        if g['bad']:
            need.update(g['good'][:4])
    rows = {}
    ids = list(need)
    for i in range(0, len(ids), 900):
        ch = ids[i:i + 900]
        for r in conn.execute('SELECT * FROM questions WHERE id IN (%s)'
                              % ','.join('?' * len(ch)), ch):
            rows[r['id']] = dict(r)
    verified, idx = {}, {}
    if os.path.exists(MAP_PATH):
        try:
            verified = {k: (v.get('linear') or v.get('latex') or '')
                        for k, v in json.load(open(MAP_PATH, encoding='utf-8')).items()
                        if v.get('verified')}
        except (ValueError, OSError):
            pass   # 词典可能正被 OCR 构建进程写入，本批先跳过词典候选
    if os.path.exists(IDX_PATH):
        idx = json.load(open(IDX_PATH, encoding='utf-8')).get('files', {})
    res = {}
    for r in conn.execute('SELECT id,path,ext,subject FROM resources'):
        res[r['id']] = dict(r)
    return bad_ids, fps, rows, verified, idx, res


def field_hit(q):
    """返回该题 R18 命中的字段集合。"""
    d = qa.r18_formula_blank(q, {})
    if not d:
        return set()
    out = set()
    for f in ('stem', 'analysis'):
        if not (q.get(f) or ''):
            continue
        qq = dict(q)
        qq['stem'] = '' if f != 'stem' else qq['stem']
        qq['analysis'] = '' if f != 'analysis' else qq['analysis']
        if qa.r18_formula_blank(qq, {}):
            out.add(f)
    return out or {'analysis'}


# ---------- 生成计划 ----------
def make_plan(bad_ids, fps, rows, verified, idx):
    """返回 (计划列表, 分级统计, 每题诊断)。计划项含 qid/rid/fields/src/code/detail。"""
    plans, diag, st = [], {}, collections.Counter()
    # 没有 question_fp 的题也要进分级清单（无指纹 ⇒ 无同题副本候选）
    covered = {q for g in fps.values() for q in g['bad']}
    for qid in bad_ids - covered:
        fps['_nofp_%d' % qid] = {'bad': [qid], 'good': []}
    for fp, g in fps.items():
        if not g['bad']:
            continue
        good = [rows[q] for q in g['good'] if q in rows]
        for qid in g['bad']:
            b = rows.get(qid)
            if not b:
                continue
            st['题'] += 1
            hit = qa.r18_formula_blank(b, {})
            d = {'qid': qid, 'rid': b['resource_id'], 'qtype': b['qtype'],
                 'fields': ','.join(sorted(field_hit(b))), 'detail': (hit or '')[:110]}
            diag[qid] = d
            if not hit:
                st['flag陈旧'] += 1
                d['action'] = 'flag_stale'
                continue
            cand = {}
            src = []
            # ① 同指纹干净副本（最可信）
            for f in sorted(field_hit(b)):
                if f == 'stem':
                    continue          # 题干是指纹来源，副本题干必然同形，不从副本改
                for gq in good:
                    v = gq.get(f) or ''
                    if not v or IMG_RE.search(v) or '【FIG:' in v:
                        continue      # 图片引用属于别的卷，换过来会串卷
                    if gq['qtype'] != b['qtype']:
                        continue
                    ha, hb = (gq.get('answer') or '').strip(), (b.get('answer') or '').strip()
                    if ha and hb and ha != hb:
                        continue      # 答案不一致，可能是另一道同题干题
                    if len(v) < len(b[f] or '') * 0.9:
                        continue
                    # 副本「不命中 R18」不等于正确：它可能塌成另一种散行形态。
                    # 只接受原文散行严重、副本明显更整齐的（#1841390 类乱码副本排除）
                    so, sv = scatter(b[f] or ''), scatter(v)
                    if not (so >= 0.20 and sv <= min(0.15, so * 0.40)):
                        continue
                    probe = dict(b)
                    probe[f] = v
                    if qa.r18_formula_blank(probe, {}):
                        continue
                    cand[f] = v
                    src.append('dup#%d' % gq['id'])
                    break
            # ② 文本层唯一可确定配对
            if not cand:
                for f in sorted(field_hit(b)):
                    v, _ = text_rebuild(b[f] or '')
                    if v:
                        cand[f] = v
                        src.append('text')
                        break
            # ③ 已核验公式图词典回填（只填空位附近的 IMG，不动别处）
            if not cand:
                for f in sorted(field_hit(b)):
                    s = b[f] or ''
                    if '【IMG:' not in s:
                        continue
                    rid = str(b['resource_id'])
                    rep = {}
                    for fn in set(IMG_RE.findall(s)):
                        h = idx.get(rid + '|' + fn)
                        if h and h in verified and verified[h]:
                            rep[fn] = verified[h]
                    if not rep:
                        continue
                    v = s
                    for fn, lin in rep.items():
                        v = v.replace('【IMG:%s】' % fn, lin)
                    if v != s and not qa.r18_formula_blank({**b, f: v}, {}):
                        cand[f] = v
                        src.append('map')
                        break
            if not cand:
                st['待源卷重建'] += 1
                d['action'] = 'pdf_rebuild'
                continue
            probe = dict(b)
            probe.update(cand)
            if qa.r18_formula_blank(probe, {}):
                st['重建后仍命中'] += 1
                d['action'] = 'pdf_rebuild'
                continue
            if qa.check_q(probe):
                st['check_q新命中'] += 1
                d['action'] = 'pdf_rebuild'
                continue
            st['可自动修'] += 1
            d['action'] = 'auto_fix'
            d['src'] = '+'.join(src)
            plans.append({'qid': qid, 'rid': b['resource_id'], 'fields': cand,
                          'src': '+'.join(src),
                          'code': 'D671-' + ('DUP' if src[0].startswith('dup') else src[0].upper()),
                          'detail': '按库内已核实文本重建 %s（来源 %s），R18 已复位'
                                    % ('/'.join(sorted(cand)), '+'.join(src))})
    return plans, st, diag


# ---------- 报告 ----------
def write_reports(conn, plans, diag, res, fixed_ids):
    os.makedirs(EXPORT, exist_ok=True)
    ts = datetime.datetime.now().strftime('%Y%m%d')
    p1 = os.path.join(EXPORT, 'R18_治理分级_%s.csv' % ts)
    with open(p1, 'w', encoding='utf-8-sig', newline='') as f:
        w = csv.writer(f)
        w.writerow(['题id', '卷id', '题型', '命中字段', '处置', '来源', '源卷类型', '源卷路径', 'R18明细'])
        for qid, d in sorted(diag.items()):
            r = res.get(d['rid'], {})
            ext = (r.get('ext') or '').lower()
            path = r.get('path') or ''
            kind = 'PDF' if ext == '.pdf' else ('DOCX' if ext in ('.docx', '.doc') else '缺失')
            if not os.path.exists(path):
                kind = '文件缺失'
            w.writerow([qid, d['rid'], d['qtype'], d['fields'], d.get('action', ''),
                        d.get('src', ''), kind, path, d['detail']])
        # 本轮已修、已不在活跃 flag 里的题也要在清单里留痕
        for qid in sorted(fixed_ids - set(diag)):
            f = conn.execute('SELECT rid FROM quality_flags WHERE qid=? AND flag=?',
                             (qid, FLAG)).fetchone()
            q = conn.execute('SELECT resource_id,qtype FROM questions WHERE id=?', (qid,)).fetchone()
            rid = f['rid'] if f else (q['resource_id'] if q else '')
            r = res.get(rid, {})
            ext = (r.get('ext') or '').lower()
            kind = 'PDF' if ext == '.pdf' else ('DOCX' if ext in ('.docx', '.doc') else '缺失')
            path = r.get('path') or ''
            if not os.path.exists(path):
                kind = '文件缺失'
            w.writerow([qid, rid, q['qtype'] if q else '', 'analysis', 'auto_fixed',
                         'D671', kind, path, '本轮已按 D671 口径重建并清 flag'])
    # 卷优先级：待源卷重建的题数降序
    cnt = collections.Counter()
    for qid, d in diag.items():
        if d.get('action') == 'pdf_rebuild':
            cnt[d['rid']] += 1
    p2 = os.path.join(EXPORT, 'R18_卷优先级_%s.csv' % ts)
    with open(p2, 'w', encoding='utf-8-sig', newline='') as f:
        w = csv.writer(f)
        w.writerow(['卷id', '待重建题数', '源卷类型', '源卷名', '源卷路径'])
        for rid, n in cnt.most_common():
            r = res.get(rid, {})
            ext = (r.get('ext') or '').lower()
            kind = 'PDF' if ext == '.pdf' else ('DOCX' if ext in ('.docx', '.doc') else '缺失')
            w.writerow([rid, n, kind, r.get('path', '').split('\\')[-1], r.get('path', '')])
    return p1, p2


# ---------- 落盘 ----------
def apply(plans, rows, conn):
    ts = datetime.datetime.now().strftime('%Y%m%d_%H%M%S')
    os.makedirs(BACKUP, exist_ok=True)
    bak = os.path.join(BACKUP, 'd671_r18_%s.jsonl' % ts)
    with open(bak, 'w', encoding='utf-8') as f:
        for p in plans:
            f.write(json.dumps(rows[p['qid']], ensure_ascii=False) + '\n')
    print('整行备份:', bak, '(%d 题)' % len(plans))
    now = datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')
    nflag = 0
    with conn:
        for p in plans:
            old = rows[p['qid']]
            for f, v in p['fields'].items():
                conn.execute('UPDATE questions SET %s=? WHERE id=?' % f, (v, p['qid']))
            n = conn.execute('UPDATE quality_flags SET active=0 WHERE qid=? AND flag=? AND active=1',
                             (p['qid'], FLAG)).rowcount
            nflag += n
            conn.execute('INSERT INTO q_review_log(qid,rid,code,action,detail,uid,at) '
                         'VALUES(?,?,?,?,?,?,?)',
                         (p['qid'], p['rid'], p['code'], 'fix',
                          p['detail'] + ('；清巡检 flag %d 条' % n), 0, now))
            # 逐字段复核：除计划内字段外一律不变
            new = dict(conn.execute('SELECT * FROM questions WHERE id=?', (p['qid'],)).fetchone())
            for k in old:
                if k not in p['fields']:
                    assert new[k] == old[k], '字段 %s 被意外改动（#%d）' % (k, p['qid'])
    print('落盘 %d 题，%d 处字段，清巡检 flag %d 条' %
          (len(plans), sum(len(p['fields']) for p in plans), nflag))
    return bak


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--apply', action='store_true')
    ap.add_argument('--scan', action='store_true', help='只出分级清单，不打印计划样本')
    ap.add_argument('--limit', type=int, default=0)
    ap.add_argument('--rids', default='')
    args = ap.parse_args()
    conn = sqlite3.connect(DB, timeout=180)
    conn.row_factory = sqlite3.Row
    conn.execute('PRAGMA busy_timeout=180000')
    t0 = datetime.datetime.now()
    bad_ids, fps, rows, verified, idx, res = load(conn)
    plans, st, diag = make_plan(bad_ids, fps, rows, verified, idx)
    print('载入 %d 题（R18 活跃 %d），耗时 %.0fs'
          % (len(rows), len(bad_ids), (datetime.datetime.now() - t0).total_seconds()))
    print('--- 分级 ---')
    for k, v in st.most_common():
        print(' %-16s %d' % (k, v))
    print('公式图词典已核验 %d 条' % len(verified))
    only = {int(x) for x in args.rids.split(',') if x.strip()}
    if only:
        plans = [p for p in plans if p['rid'] in only]
    if args.limit:
        plans = plans[:args.limit]
    print('本批计划 %d 题' % len(plans))
    if not args.scan:
        codes = collections.Counter(p['code'] for p in plans)
        print('来源分布', dict(codes))
        for p in plans[:6]:
            old = rows[p['qid']]
            print('=' * 74)
            print('#%d rid=%d %s %s' % (p['qid'], p['rid'], p['code'], p['src']))
            for f, v in p['fields'].items():
                print(' OLD %s: %s' % (f, (old[f] or '')[:200].replace('\n', ' ⏎ ')))
                print(' NEW %s: %s' % (f, v[:200].replace('\n', ' ⏎ ')))
    fixed = {r[0] for r in conn.execute(
        "SELECT qid FROM q_review_log WHERE code LIKE 'D671-%'")}
    p1, p2 = write_reports(conn, plans, diag, res, fixed)
    print('分级清单:', p1)
    print('卷优先级:', p2)
    if args.apply and plans:
        apply(plans, rows, conn)
    elif not args.apply:
        print('[dry-run] 未落盘。加 --apply 执行。')
    conn.close()


if __name__ == '__main__':
    main()

# -*- coding: utf-8 -*-
"""初中数学重解析 v2：
1) 抽取时保留全部图片，WMF/EMF 高倍渲染、小图放大
2) 修选项粘连（B．x+2yC．→B．x+2y C．），保证选择题四个选项
3) 答案三级来源：卷内答案区 -> 同目录答案卷按题号 -> 留空待补
4) 题干说“如图/第N题图”但没挂上图时，就近/按题号找回图片
"""
import os
import re
import json
import time
import traceback

import db
import parser
import textkit
import imgprep
import answer_index
import ingest
from normalize import stem_key as _stem_key

MEDIA_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'data', 'media')

NUM_START = re.compile(r'^\s*(\d{1,2})\s*[．.、]\s*\S')
IMG_MARK = re.compile(r'【IMG:([^】]+)】')
FIG_HINT = re.compile(r'如\s*[图圖]|下\s*图|上\s*图|图\s*中|图示|见图|如图')
PAGE_TAIL = re.compile(r'^\s*第\s*\d+\s*页\s*共\s*\d+\s*页\s*$')


def fix_option_lines(lines):
    """把粘在一起的选项标签拆开：x+2yC．-x-2y -> x+2y C．-x-2y"""
    out = []
    for ln in lines:
        if not ln:
            out.append(ln)
            continue
        s = ln
        if re.search(r'[B-D]\s*[．.、)）]', s):
            s2 = re.sub(r'(?<=[^\s])[ \t]?(?=([B-D])\s*[．.、)）])', ' ', s)
            # 只在拆分后标签序列仍递增时采用，避免把数学式拆坏
            def labels(x):
                return [chr(ord(c) - 0xFEE0) if 'Ａ' <= c <= 'Ｄ' else c
                        for c in re.findall(r'[A-DＡ-Ｄ]\s*(?=[．.、)）])', x)]
            l1, l2 = labels(s), labels(s2)
            if l2 and len(l2) >= len(l1) and all(a <= b for a, b in zip(l2, l2[1:])):
                s = s2
        s = re.sub(r'[ \t]{3,}', '  ', s)
        out.append(s)
    return out


def prep_lines(lines):
    out = []
    for ln in lines:
        s = (ln or '').strip()
        if not s:
            out.append('')
            continue
        if PAGE_TAIL.match(s):
            continue
        out.append(s)
    return fix_option_lines(out)


def _png_marker(lines, media_dir):
    """wmf/emf 转 png 后把标记改成 png，避免前端取不到"""
    conv = {}
    for fn in os.listdir(media_dir):
        if fn.lower().endswith(('.wmf', '.emf')):
            alt = os.path.splitext(fn)[0] + '.png'
            if os.path.exists(os.path.join(media_dir, alt)):
                conv[fn] = alt
    if not conv:
        return lines
    out = []
    for ln in lines:
        for a, b in conv.items():
            if a in ln:
                ln = ln.replace(a, b)
        out.append(ln)
    return out


def _remap(qs, media_dir):
    """wmf/emf 已转成 png 的，把题目里的引用改到 png 上"""
    conv = {}
    try:
        names = os.listdir(media_dir)
    except Exception:
        return
    for fn in names:
        if fn.lower().endswith(('.wmf', '.emf')):
            alt = os.path.splitext(fn)[0] + '.png'
            if os.path.exists(os.path.join(media_dir, alt)):
                conv[fn] = alt

    def rep(s):
        if not isinstance(s, str) or not conv:
            return s
        for a, b in conv.items():
            if a in s:
                s = s.replace(a, b)
        return s

    for i, q in enumerate(qs, 1):
        q['seq'] = i
        q['stem'] = rep(q.get('stem') or '')
        q['analysis'] = rep(q.get('analysis') or '')
        q['options'] = [rep(o) for o in (q.get('options') or [])]
        imgs = []
        for fn in q.get('images') or []:
            fn = conv.get(fn, fn)
            if fn not in imgs and os.path.exists(os.path.join(media_dir, fn)):
                imgs.append(fn)
        q['images'] = imgs


def attach_images(qs, lines, media_dir):
    """补挂图片：题干说“如图”却没图，就近或按“第N题图”找回"""
    have = set()
    for q in qs:
        for fn in q.get('images') or []:
            have.add(fn)
        for o in q.get('options') or []:
            for fn in IMG_MARK.findall(o if isinstance(o, str) else ''):
                have.add(fn)
        for fn in IMG_MARK.findall(q.get('analysis') or ''):
            have.add(fn)
    pos = {}
    for i, ln in enumerate(lines):
        for fn in IMG_MARK.findall(ln or ''):
            pos.setdefault(fn, i)
    orphans = [(pos[fn], fn) for fn in pos if fn not in have]
    if not orphans:
        return 0
    orphans.sort()
    starts = [i for i, ln in enumerate(lines) if NUM_START.match(ln or '')]
    fixed = 0
    # 1) 明确的“第N题图”
    for q in qs:
        if q.get('images'):
            continue
        pat = re.compile(r'第\s*%d\s*题\s*图' % (q.get('seq') or 0))
        for i, ln in enumerate(lines):
            if pat.search(ln or ''):
                fns = IMG_MARK.findall(ln or '')
                if fns:
                    q['images'] = [fns[0]]
                    orphans = [(p, f) for p, f in orphans if f != fns[0]]
                    fixed += 1
                break
    # 2) 就近挂给“如图但无图”的题
    if len(starts) >= len(qs) and qs:
        span = (len(starts) - len(qs))
        idx_map = starts if span <= 1 else starts[:len(qs)]
        for k, q in enumerate(qs):
            if q.get('images'):
                continue
            if not FIG_HINT.search(q.get('stem') or ''):
                continue
            if k >= len(idx_map):
                break
            base = idx_map[k]
            cand = [(abs(p - base), p, f) for p, f in orphans if abs(p - base) <= 8]
            if not cand:
                continue
            cand.sort()
            q['images'] = [cand[0][2]]
            orphans = [(p, f) for p, f in orphans if f != cand[0][2]]
            fixed += 1
    return fixed


def _rescue_options(q, lines):
    """选项不足 4 个时，从题目附近的行里重新切一次"""
    seq = q.get('seq')
    starts = [i for i, ln in enumerate(lines) if NUM_START.match(ln or '')]
    if not starts or seq is None or seq > len(starts):
        return
    i = starts[seq - 1]
    chunk = ' '.join(lines[i:i + 12])
    labs = list(re.finditer(r'([A-D])\s*[．.、)）]\s*', chunk))
    if len(labs) < 4:
        return
    opts = []
    for k, m in enumerate(labs[:4]):
        end = labs[k + 1].start() if k + 1 < 4 else len(chunk)
        opts.append(chunk[m.end():end].strip())
    if len(opts) == 4 and all(o for o in opts):
        q['options'] = opts


OPT_INLINE = re.compile(r'(?:(?<=[\s）)。．.、】])|^)([A-D])\s*[．.、)）]\s*')


def split_tail_options(q):
    """选项被粘在题干末尾（“（ ）A．1个 B．2个 C．3个 D．4个”）：切出来并改判选择题"""
    if q.get('options'):
        return False
    text = q.get('stem') or ''
    labs = [(m.start(), m.end(), m.group(1)) for m in OPT_INLINE.finditer(text)]
    seq = []
    for pos, end, ch in labs:
        if len(seq) >= 4:
            break
        if not seq and ch == 'A':
            seq.append((pos, end))
        elif seq and ch == 'ABCD'[len(seq)]:
            seq.append((pos, end))
    if len(seq) < 4:
        return False
    # 选项前必须是一道完整题干（有一定长度，或已在括号处收尾）
    head = text[:seq[0][0]].rstrip()
    if len(_stem_key(head)) < 6:
        return False
    opts = []
    for k in range(4):
        end = seq[k + 1][0] if k + 1 < 4 else len(text)
        opts.append(text[seq[k][1]:end].strip(' ．.、;；'))
    if not all(opts):
        return False
    q['stem'] = head
    q['options'] = opts
    q['qtype'] = 'choice'
    return True


def collect_images(q):
    fns = list(q.get('images') or [])
    for s in [q.get('stem') or '', q.get('analysis') or ''] + list(q.get('options') or []):
        for fn in IMG_MARK.findall(s if isinstance(s, str) else ''):
            if fn not in fns:
                fns.append(fn)
    q['images'] = fns



def _norm_judge(a):
    a = (a or '').strip().strip('。．.')
    if a in ('√', '对', '正确', 'T', 't', '是'):
        return '对'
    if a in ('×', 'x', 'X', '错', '错误', 'F', 'f', '否'):
        return '错'
    if re.match(r'^(对|错|√|×)', a):
        return '对' if re.match(r'^(对|√)', a) else '错'
    return ''


def parse_paper(rid):
    r = db.q1('SELECT * FROM resources WHERE id=?', (rid,))
    if not r:
        return {'ok': False, 'msg': '资源不存在'}
    media_dir = os.path.join(MEDIA_DIR, str(rid))
    os.makedirs(media_dir, exist_ok=True)
    t0 = time.time()
    lines, _ = textkit.extract_text_lines(r['path'], media_dir, 'p%d' % rid)
    lines = prep_lines(lines)
    text_len = sum(len(x) for x in lines)
    if text_len < 150:
        return {'ok': False, 'status': 'scanned', 'msg': '文本过少'}

    qs = parser.parse_lines(lines, unit_hint=r['unit'] or '', subject='数学')
    if not qs:
        return {'ok': False, 'status': 'failed', 'msg': '未解析出题目'}
    for i, q in enumerate(qs, 1):
        q['seq'] = i

    fig_fixed = attach_images(qs, lines, media_dir)

    # 只转换题目真正引用到的图片：一份卷几百张公式图，全转要 100 秒
    ref = set()
    for q in qs:
        for s in [q.get('stem') or '', q.get('analysis') or ''] + list(q.get('options') or []):
            ref.update(IMG_MARK.findall(s if isinstance(s, str) else ''))
    prep = imgprep.process(media_dir, only=ref)
    _remap(qs, media_dir)

    # 答案：先卷内（parse_lines 已做），再同目录答案卷
    sib, used = {}, []
    try:
        sib, used = answer_index.answers_for(r['path'], qs)
    except Exception:
        pass
    for q in qs:
        if not q.get('answer') and sib.get(q['seq']):
            q['answer'] = sib[q['seq']]
            q['has_answer'] = 1
    # 同卷旧答案兜底（清空前的备份，按题干前 14 字对齐）
    old_fixed = 0
    try:
        import old_answers
        old_fixed = old_answers.fill(rid, qs)
    except Exception:
        old_fixed = 0

    dropped = 0
    kept = []
    try:
        import unsplit_fix, ans_split
    except Exception:
        unsplit_fix = ans_split = None
    for q in qs:
        qt = q['qtype']
        if qt in ('choice', 'multi', 'solve', 'fill'):
            split_tail_options(q)
            qt = q['qtype']
        if unsplit_fix and unsplit_fix.apply(q):
            qt = q['qtype']
        if ans_split:
            ans_split.apply(q)
        opts = q.get('options') or []
        if qt in ('choice', 'multi') and len(opts) < 4:
            _rescue_options(q, lines)
            opts = q.get('options') or []
        if qt in ('choice', 'multi') and len(opts) < 4:
            dropped += 1
            continue
        if qt == 'judge':
            a = _norm_judge(q.get('answer'))
            q['answer'] = a
        collect_images(q)
        # 有无答案按题型重新定
        a = (q.get('answer') or '').strip()
        if qt in ('choice', 'multi'):
            q['has_answer'] = 1 if re.match(r'^[A-DＡ-Ｄ]$', a) else 0
        elif qt == 'judge':
            q['has_answer'] = 1 if a in ('对', '错') else 0
        else:
            q['has_answer'] = 1 if a else 0
        if len(_stem_key(q.get('stem'))) < 4 and not opts:
            dropped += 1
            continue
        kept.append(q)
    for i, q in enumerate(kept, 1):
        q['seq'] = i

    n_ans = sum(1 for q in kept if q.get('answer'))
    status = 'parsed' if n_ans else 'noanswer'
    ingest.save_questions(rid, kept, status,
                          '重建：题 %d 答 %d 补图 %d 丢弃 %d' % (len(kept), n_ans, fig_fixed, dropped),
                          quality=0, difficulty='中')
    return {'ok': True, 'status': status, 'count': len(kept), 'answers': n_ans,
            'fig_fixed': fig_fixed, 'dropped': dropped,
            'img': prep, 'seconds': round(time.time() - t0, 1),
            'sib': [os.path.basename(p) for p in used] if 'used' in dir() else []}


if __name__ == '__main__':
    import sys
    db.init_db()
    for x in sys.argv[1:]:
        print(x, parse_paper(int(x)))

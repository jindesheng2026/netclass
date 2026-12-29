# -*- coding: utf-8 -*-
"""老师补录答案：手工批量填答案 / 从配对解析版自动抄答案"""
import os
import re
import db
from parser import _finalize_answer
from normalize import match_key as _norm
from normalize import paper_name_key as _stem_key


def parse_bulk(text):
    """支持 1-5 DBCAA / 1.A 2.B / 1 A / 3:对 等写法，返回 {题号: 答案}"""
    out = {}
    if not text:
        return out
    t = text.replace('，', ' ').replace('；', ' ').replace('\n', '；')
    for m in re.finditer(r'(\d+)\s*[-~—]\s*(\d+)\s*[:：]?\s*([A-Da-d√×✓✗对错]{1,20}|\S+\s*[;；])', t):
        a, b, seqv = int(m.group(1)), int(m.group(2)), m.group(3).strip()
        seqv = re.sub(r'[;；]', '', seqv)
        if b - a + 1 == len(seqv):
            for i, ch in enumerate(seqv):
                out[a + i] = ch
    for m in re.finditer(r'(\d+)\s*[.、:：)]\s*([A-Da-d]{1,4}|对|错|正确|错误|√|×|[^\s；;]{1,30})', t):
        out.setdefault(int(m.group(1)), m.group(2).strip())
    for m in re.finditer(r'(?:^|[；;])\s*(\d+)\s+([^\s；;]{1,30})', t):
        out.setdefault(int(m.group(1)), m.group(2).strip())
    return out


def apply_answers(rid, mapping, overwrite=False):
    """mapping: {seq: answer}。返回 (写入题数, 仍缺答案题数, 无效项)"""
    qs = db.qall('SELECT * FROM questions WHERE resource_id=? ORDER BY seq', (rid,))
    by_seq = {q['seq']: q for q in qs}
    written, invalid = 0, []
    for seq, val in mapping.items():
        q = by_seq.get(seq)
        val = (val or '').strip()
        if not q or not val:
            continue
        if q['has_answer'] and not overwrite:
            continue
        norm_a, can = _finalize_answer(q['qtype'], val)
        if not can:
            invalid.append(seq)
            continue
        db.execute('UPDATE questions SET answer=?, has_answer=1 WHERE id=?', (norm_a, q['id']))
        written += 1
    refresh(rid)
    left = db.q1('SELECT COUNT(*) c FROM questions WHERE resource_id=? AND has_answer=0', (rid,))['c']
    return written, left, invalid


def refresh(rid):
    row = db.q1('SELECT COUNT(*) n, SUM(has_answer) ha FROM questions WHERE resource_id=?', (rid,))
    n, ha = row['n'] or 0, row['ha'] or 0
    quality = round(100.0 * ha / n) if n else 0
    status = 'parsed' if ha >= 1 else 'noanswer'
    db.execute('UPDATE resources SET question_count=?, answer_count=?, quality=?, parse_status=? WHERE id=?',
               (n, ha, quality, status, rid))


def find_pair(rid):
    """在同一目录里找 原卷版↔解析版 的配对文件"""
    r = db.q1('SELECT * FROM resources WHERE id=?', (rid,))
    if not r:
        return None
    base = os.path.dirname(r['path'])
    name = r['name']
    cands = []
    for pat, rep in [(r'原卷版', '解析版'), (r'解析版', '原卷版'), (r'学生版', '教师版'),
                     (r'教师版', '学生版'), (r'（原卷）', '（解析）')]:
        if re.search(pat, name):
            cands.append(re.sub(pat, rep, name))
    if not cands:
        stem = os.path.splitext(name)[0]
        cands = [stem + '（解析版）' + os.path.splitext(name)[1], stem + '（教师版）' + os.path.splitext(name)[1]]
    for cname in cands:
        row = db.q1('SELECT * FROM resources WHERE path=? AND dup_of IS NULL', (os.path.join(base, cname),))
        if row and row['id'] != rid and row['answer_count'] >= 1:
            return row
    return None


def strict_find_pair(rid):
    """同目录、文件名去掉修饰后完全一致、且已有答案的兄弟文件"""
    r = db.q1('SELECT * FROM resources WHERE id=?', (rid,))
    if not r:
        return None
    key = _stem_key(r['name'])
    if len(key) < 6:
        return None
    rows = db.qall("""SELECT id,name,path,answer_count FROM resources
                      WHERE dup_of IS NULL AND is_exam=1 AND answer_count>=3
                        AND path LIKE ?""",
                   (os.path.dirname(r['path']) + os.sep + '%',))
    cands = [c for c in rows if c['id'] != rid and _stem_key(c['name']) == key]
    if not cands:
        return None
    return max(cands, key=lambda c: c['answer_count'])


def pair_boost(rid):
    """解析完仍缺答案时，从同目录兄弟文件严格抄答案"""
    p = strict_find_pair(rid)
    if not p:
        return 0, 0
    w, left = copy_pair_answers(rid, p['id'], strict=True)
    return w, left


def copy_pair_answers(rid, src_rid, strict=False):
    """从配对的解析版抄答案：题干/题号/相似度/顺序四层匹配
    strict=True 时不按顺序硬对齐，只抄题干确实相似的题（更安全）"""
    import difflib
    src = db.qall('SELECT * FROM questions WHERE resource_id=? AND has_answer=1 ORDER BY seq', (src_rid,))
    dst = db.qall('SELECT * FROM questions WHERE resource_id=? ORDER BY seq', (rid,))
    if not src or not dst:
        return 0, len(dst)
    src_norm = {q['seq']: _norm(q['stem'])[:60] for q in src}
    used_src = set()
    mapping = {}

    def take(d, s):
        mapping[d['seq']] = s['answer']
        used_src.add(s['seq'])

    # 1) 题干前缀完全一致
    by_stem = {}
    for s in src:
        by_stem.setdefault(_norm(s['stem'])[:28], s)
    for q in dst:
        if q['has_answer']:
            continue
        c = by_stem.get(_norm(q['stem'])[:28])
        if c and c['qtype'] == q['qtype'] and c['seq'] not in used_src:
            take(q, c)

    # 2) 同题号 + 题型一致 + 相似度 0.5
    src_seq = {s['seq']: s for s in src}
    for q in dst:
        if q['seq'] in mapping or q['has_answer']:
            continue
        s = src_seq.get(q['seq'])
        if not s or s['qtype'] != q['qtype'] or s['seq'] in used_src:
            continue
        if difflib.SequenceMatcher(None, _norm(q['stem'])[:60], src_norm[s['seq']]).ratio() >= 0.5:
            take(q, s)

    # 3) 全卷最相似的未用同题型题（容许题号错位）
    for q in dst:
        if q['seq'] in mapping or q['has_answer']:
            continue
        key = _norm(q['stem'])[:60]
        if len(key) < 6:
            continue
        best, best_r = None, 0
        for s in src:
            if s['qtype'] != q['qtype'] or s['seq'] in used_src:
                continue
            r2 = difflib.SequenceMatcher(None, key, src_norm[s['seq']]).ratio()
            if r2 > best_r:
                best, best_r = s, r2
        if best and best_r >= (0.65 if strict else 0.55):
            take(q, best)

    # 4) 同题型数量相等时按顺序对齐（同一份卷子，填空/选择顺序稳定）
    if not strict:
        for t in ('fill', 'choice', 'judge'):
            d_list = [q for q in dst if q['qtype'] == t and q['seq'] not in mapping and not q['has_answer']]
            s_list = [s for s in src if s['qtype'] == t and s['seq'] not in used_src]
            if d_list and len(d_list) == len(s_list):
                for d, s in zip(d_list, s_list):
                    take(d, s)

    written, left, invalid = apply_answers(rid, mapping, overwrite=False)
    return written, left

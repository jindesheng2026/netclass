"""学生版 / 教师版 docx 成对重解析：题干取学生版，答案从教师版按题对齐搬过来

用法：
  python reparse_pairs.py dry [路径关键字] [数量]
  python reparse_pairs.py run [路径关键字] [数量]

修复背景：这类「专题NN …（压轴题型）」的卷子用「例1．例2．」编号，
老解析器只认阿拉伯数字，一份 13 题的卷子只出 3~8 题。
"""
import os
import re
import sys
import threading

import db
import ingest
import parser
import textkit
from normalize import stem_key as _norm
from normalize import fingerprint as _stem_key

MEDIA = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'data', 'media')
_LINES = {}


def _teacher_path(p):
    """学生版 → 教师版；文件名里的空格/下划线差异要容忍（「（教师版） .docx」很常见）"""
    d, fn = os.path.split(p)
    cand = None
    for a, b in (('（学生版）', '（教师版）'), ('(学生版)', '(教师版)'), ('学生版', '教师版')):
        if a in fn:
            cand = fn.replace(a, b)
            break
    if cand is None:
        return None
    cp = os.path.join(d, cand)
    if os.path.exists(cp):
        return cp
    key = re.sub(r'[\s_（）()]', '', cand)
    try:
        for f in os.listdir(d):
            if re.sub(r'[\s_（）()]', '', f) == key:
                return os.path.join(d, f)
    except Exception:
        pass
    return None


def _parse(path, rid, unit='', subject='', pfx=None, key=None):
    media_dir = os.path.join(MEDIA, str(rid))
    os.makedirs(media_dir, exist_ok=True)
    lines, _imgs = textkit.extract_text_lines(path, media_dir, pfx or ('p%s' % rid))
    _LINES[key or str(rid)] = lines
    textkit.convert_wmf_to_png(media_dir)
    qs = parser.try_multi_set(lines, subject=subject, unit_hint=unit)
    if qs is None:
        qs = parser.parse_lines(lines, unit_hint=unit, subject=subject)
    for i, q in enumerate(qs, 1):
        q['seq'] = i
    return qs


def _label_ranges(lines):
    """按「1．2．3．」题号行切段，返回 {题号: (起, 止)}；题号不连续就返回空"""
    idx = []
    for i, ln in enumerate(lines):
        m = re.match(r'^\s*(\d{1,3})\s*[.、．]', ln)
        if m:
            idx.append((int(m.group(1)), i))
    if len(idx) < 3:
        return {}
    nums = [n for n, _ in idx]
    if nums != sorted(nums) or nums[0] != 1:
        return {}
    return {n: (i, idx[k + 1][1] if k + 1 < len(idx) else len(lines))
            for k, (n, i) in enumerate(idx)}


def _pick_in(lines, a, b):
    for ln in lines[a:b]:
        m = re.search(r'(?:故选|应选)[:：]?\s*([A-D])(?![A-Za-z])', ln)
        if m:
            return m.group(1)
    return ''


def _scan_pick(lines, stem, limit=120):
    """教师版里选择题答案常写在「故选：A」，按题干定位后向下扫一段抓字母"""
    ns = _norm(stem)
    start = None
    for klen in (16, 12, 10):
        key = ns[:klen]
        if len(key) < 6:
            break
        for i, ln in enumerate(lines):
            if key in _norm(ln):
                start = i
                break
        if start is not None:
            break
    if start is None:
        return ''
    for ln in lines[start + 1:start + limit]:
        if re.match(r'^\s*\d{1,3}\s*[.、．]', ln) or '【典例' in ln or '【变式' in ln:
            break
        m = re.search(r'(?:故选|应选|答案)[:：]?\s*([A-D])(?![A-Za-z])', ln)
        if m:
            return m.group(1)
    return ''


def _short_answer(q):
    """压轴讲练卷：答案散在解题过程里，取「故答案为：X」，取不到就记「见解析」"""
    txt = (q.get('answer') or '') + ' ' + (q.get('analysis') or '')
    vals = re.findall(r'故答案为[:：]\s*([^；;\n]+)', txt)
    if vals:
        vals = [v.strip(' 。．') for v in vals if v.strip(' 。．')]
        if vals:
            return '；'.join(vals[:6])
    # 选择题：教师版常写「故选：A」「应选 B」
    pick = re.findall(r'(?:故选|应选|答案)[:：]?\s*([A-D])(?![A-Za-z])', txt)
    if pick:
        return pick[-1]
    if '见解析' in txt or '解：' in txt or '证明：' in txt:
        return '见解析'
    return ''


def _fill_answers(student, teacher, tlines=None):
    """按题干前缀把教师版答案搬到学生版上"""
    used = set()
    got = 0
    ranges = _label_ranges(tlines) if tlines else {}
    for q in student:
        key = _stem_key(q['stem'])
        hit = None
        for k, t in enumerate(teacher):
            if k in used:
                continue
            if _stem_key(t['stem']) == key:
                hit = k
                break
        if hit is not None:
            used.add(hit)
            t = teacher[hit]
            ans = _short_answer(t)
            if not ans and ranges:
                a, b = ranges.get(t['seq'], (None, None))
                if a is not None:
                    ans = _pick_in(tlines, a, b)
            if not ans and tlines:
                ans = _scan_pick(tlines, t['stem'])
            if ans:
                q['answer'] = ans
                q['analysis'] = (t.get('analysis') or '')[:900]
                q['has_answer'] = 1
                got += 1
    return got


def _run_one(row, mode):
    rid, path, name = row['id'], row['path'], row['name']
    if not os.path.exists(path):
        return None
    qs = _parse(path, rid, subject='数学')
    tp = _teacher_path(path)
    tqs = []
    if tp and os.path.exists(tp):
        # 教师版图片也放进同一 media 目录（加点前缀区分），网页才能按 rid 取到
        tqs = _parse(tp, rid, subject='数学', pfx='t%s' % rid, key=str(rid) + '_t')
    got = _fill_answers(qs, tqs, _LINES.get(str(rid) + '_t')) if tqs else 0
    old = row['question_count'] or 0
    return dict(rid=rid, name=name, n=len(qs), got=got, old=old, t=len(tqs), qs=qs)


def main(mode='dry', key='', limit=0, ans0=False):
    sql = ("SELECT id,name,path,question_count,answer_count FROM resources "
           "WHERE ext='.docx' AND name LIKE '%学生版%' AND name NOT LIKE '~$%'")
    args = []
    if ans0:
        # 只补「一条答案都没有」的卷
        sql += " AND COALESCE(answer_count,0)=0"
    if key:
        sql += " AND path LIKE ?"
        args.append('%' + key + '%')
    sql += " ORDER BY path"
    rows = db.qall(sql, args)
    if limit:
        rows = rows[:limit]
    print('候选 %d 份，模式 %s' % (len(rows), mode), flush=True)
    tot_old = tot_new = tot_ans = 0
    done = 0
    for row in rows:
        box = {}

        def work():
            try:
                box['r'] = _run_one(row, mode)
            except Exception as e:
                box['e'] = e

        th = threading.Thread(target=work, daemon=True)
        th.start()
        th.join(180)
        if th.is_alive():
            print('  跳过（超时）%s' % row['name'][:40], flush=True)
            continue
        if 'e' in box:
            print('  失败 %s：%s' % (row['name'][:40], box['e']), flush=True)
            continue
        r = box.get('r')
        if not r:
            continue
        flag = ''
        if r['n'] < 3:
            flag = '题太少，跳过'
        if ans0 and r['got'] == 0:
            flag = '没配上答案，跳过'
        print('  %-52s 旧 %3d → 新 %3d（教师版 %3d，配上答案 %3d）%s'
              % (r['name'][:52], r['old'], r['n'], r['t'], r['got'], flag), flush=True)
        if mode == 'run' and not flag:
            ingest.save_questions(r['rid'], r['qs'], 'noanswer' if r['got'] == 0 else 'parsed',
                                  '成对重解析：%d 题，%d 条答案' % (r['n'], r['got']),
                                  quality=85 if r['got'] else 60, difficulty=ingest._difficulty(r['name']))
            done += 1
            tot_old += r['old']
            tot_new += r['n']
            tot_ans += r['got']
    if mode == 'run':
        print('写入 %d 份：题量 %d → %d，补答案 %d 条' % (done, tot_old, tot_new, tot_ans), flush=True)


if __name__ == '__main__':
    main(sys.argv[1] if len(sys.argv) > 1 else 'dry',
         sys.argv[2] if len(sys.argv) > 2 else '',
         int(sys.argv[3]) if len(sys.argv) > 3 else 0,
         len(sys.argv) > 4 and sys.argv[4] == 'ans0')

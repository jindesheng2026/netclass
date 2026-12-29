# -*- coding: utf-8 -*-
"""初中物理/化学 133 卷「只解析出 0-2 题」的分流处置

三类：
  A 非试卷（答案卷/答题卡/知识点集锦/复习资料）→ 不解析，标 scanned + 说明
  B 乱码 PDF / 纯图卷（水印层 + 图片正文）      → 标 scanned（待 OCR）
  C 真试卷 → 四种切分策略取最优，≥3 题才入库
用法:
  python tools/rescue_failed133.py          # 执行
  python tools/rescue_failed133.py dry      # 只看分类与可救数量
"""
import csv
import json
import os
import re
import sqlite3
import sys
import time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(ROOT)
sys.path.insert(0, '.')

import textkit            # noqa: E402
import parser             # noqa: E402

LIST = 'data/物理化学_解析失败清单.csv'
LOG = 'data/_rescue133.jsonl'

NOISE = re.compile(r'答案|答题卡|答题纸|答题卷|知识[点]?(?:集锦|总结|梳理|清单)|思维导图|口诀'
                   r'|考点明细|公式总结|目录|考纲|元素周期表|说课|点评|复习精品|明细表')
GARBAGE = re.compile(r'\(cid:\d+\)|[\ufffd]|QQAB|政策、资讯|静中出效率')
INSTR = re.compile(r'^(注意事项|答题前|本试卷|考生务必|选择题答案|请将答案|请用2B|答题卡|考试时间|满分)')
IMG_RE = re.compile(r'【(?:IMG|FIG):([^】]+)】')


def join_num(lines):
    """题号独占一行：与下一非空行合并为「N．题干」"""
    if sum(1 for l in lines if re.match(r'^\s*\d{1,3}\s*[.．、]?\s*$', l)) < 3:
        return lines
    out = []
    i = 0
    while i < len(lines):
        m = re.match(r'^\s*(\d{1,3})\s*[.．、]?\s*$', lines[i])
        if m:
            j = i + 1
            while j < len(lines) and not lines[j].strip():
                j += 1
            if j < len(lines) and len(lines[j].strip()) >= 4:
                out.append('%s．%s' % (m.group(1), lines[j].strip()))
                i = j + 1
                continue
        out.append(lines[i])
        i += 1
    return out


def force_prefix(lines):
    """强制剥掉题号前的来源标记「（安徽合肥市）3．…」"""
    pat = re.compile(r'^([^\d]{1,14}?)(\d{1,2})\s*[.．、]\s*(?=[^\d])')
    out = []
    for l in lines:
        m = pat.match(l)
        if m and len(m.group(1).strip()) <= 12:
            out.append('%s．%s' % (m.group(2), l[m.end():].strip()))
        else:
            out.append(l)
    return out


def parse_loose(r):
    """增强解析：四种切分策略取题数最多的一种"""
    rid = r['id']
    media_dir = os.path.join(parser.MEDIA_DIR, str(rid))
    os.makedirs(media_dir, exist_ok=True)
    lines, _images = textkit.extract_text_lines(r['path'], media_dir, 'p%d' % rid)
    try:
        textkit.convert_wmf_to_png(media_dir)
    except Exception:
        pass
    text_len = sum(len(x) for x in lines)
    if text_len < 150:
        return 'scanned', [], '文本过少（图片版）', 0
    best, mode = [], 'orig'
    for name, ls in (('orig', lines), ('join', join_num(lines)),
                     ('prefix', force_prefix(lines)), ('both', force_prefix(join_num(lines)))):
        qs = parser.parse_lines(ls, unit_hint=r['unit'] or '', subject=r['subject'] or '')
        if len(qs) > len(best):
            best, mode = qs, name
    qs = [q for q in best if not INSTR.match((q.get('stem') or '').strip())]
    try:
        import unsplit_fix
        import ans_split
        for q in qs:
            unsplit_fix.apply(q)
            ans_split.apply(q)
    except Exception:
        pass
    for i, q in enumerate(qs, 1):
        q['seq'] = i
    qs = [q for q in qs if not (len(re.sub(r'\s', '', q.get('stem') or '')) <= 2
                                and not IMG_RE.search(q.get('stem') or ''))]
    for k, q in enumerate(qs, 1):
        q['seq'] = k
        for fn in IMG_RE.findall(q.get('stem') or ''):
            if fn not in q['images']:
                q['images'].append(fn)
        fixed = []
        for fn in q['images']:
            if fn.lower().endswith(('.wmf', '.emf')):
                alt = os.path.splitext(fn)[0] + '.png'
                if os.path.exists(os.path.join(media_dir, alt)):
                    fn = alt
                else:
                    continue
            if os.path.exists(os.path.join(media_dir, fn)):
                fixed.append(fn)
        q['images'] = fixed
    n_ans = sum(1 for q in qs if q.get('has_answer'))
    status = 'parsed' if n_ans >= 1 else 'noanswer'
    choice_qs = [q for q in qs if q['qtype'] in ('choice', 'multi')]
    sane = sum(1 for q in choice_qs if 2 <= len(q['options']) <= 5)
    opt_rate = (sane / float(len(choice_qs))) if choice_qs else 1.0
    ans_rate = n_ans / float(len(qs)) if qs else 0.0
    q_rate = min(1.0, len(qs) / 10.0)
    quality = int(round((0.55 * ans_rate + 0.3 * opt_rate + 0.15 * q_rate) * 100))
    msg = '增强解析[%s] 题目 %d，有答案 %d，文本 %d 字，质量 %d' % (mode, len(qs), n_ans, text_len, quality)
    return status, qs, msg, quality


def main():
    dry = 'dry' in sys.argv
    c = sqlite3.connect('data/app.db', timeout=60)
    c.row_factory = sqlite3.Row
    rows = list(csv.DictReader(open(LIST, encoding='utf-8-sig')))
    plan = []
    for row in rows:
        rid = int(row['id'])
        r = c.execute('SELECT * FROM resources WHERE id=?', (rid,)).fetchone()
        if not r:
            continue
        r = dict(r)
        try:
            lines, _ = textkit.extract_text_lines(r['path'], None, 'x')
            txt = '\n'.join(lines)
        except Exception as e:
            plan.append((rid, r['name'], '抽取异常', str(e)[:50]))
            continue
        n = len(txt.strip())
        if NOISE.search(r['name']):
            kind = 'A非试卷'
        elif len(GARBAGE.findall(txt)) >= 5 or n < 200:
            kind = 'B图片/乱码'
        else:
            kind = 'C真试卷'
        plan.append((rid, r['name'], kind, '%d字' % n))

    from collections import Counter
    print('分类:', Counter(p[2] for p in plan).most_common())
    stamp = time.strftime('%Y-%m-%d %H:%M:%S')
    log = open(LOG, 'a', encoding='utf-8')
    log.write('\n===== %s =====\n' % stamp)
    from collections import Counter as C2
    stat = C2()
    for rid, name, kind, info in plan:
        r = dict(c.execute('SELECT * FROM resources WHERE id=?', (rid,)).fetchone())
        if kind == 'A非试卷':
            if not dry:
                c.execute("UPDATE resources SET parse_status='scanned', question_count=0, answer_count=0, "
                          "parse_msg='非试卷（答案卷/答题卡/复习资料），不入题库' WHERE id=?", (rid,))
            stat['A非试卷→scanned'] += 1
            rec = {'id': rid, 'kind': kind, 'action': 'scanned', 'name': name[:40]}
        elif kind == 'B图片/乱码':
            if not dry:
                c.execute("UPDATE resources SET parse_status='scanned', question_count=0, answer_count=0, "
                          "parse_msg=? WHERE id=?", ('图片版正文（%s），需OCR' % info, rid))
            stat['B图片/乱码→scanned'] += 1
            rec = {'id': rid, 'kind': kind, 'action': 'scanned', 'name': name[:40]}
        else:
            if dry:
                st, qs, msg, qual = 'dry', [], '', 0
                stat['C真试卷'] += 1
                rec = {'id': rid, 'kind': kind, 'action': 'dry'}
            else:
                try:
                    st, qs, msg, qual = parse_loose(r)
                except Exception as e:
                    st, qs, msg, qual = 'failed', [], '增强解析异常: %s' % str(e)[:200], 0
                if len(qs) >= 3:
                    import ingest
                    ingest.save_questions(rid, qs, st, msg, qual, ingest._difficulty(name))
                    stat['C真试卷→入库'] += 1
                    rec = {'id': rid, 'kind': kind, 'action': 'saved', 'nq': len(qs),
                           'nans': sum(1 for q in qs if q.get('has_answer')), 'msg': msg}
                else:
                    c.execute("UPDATE resources SET parse_status='scanned', question_count=0, answer_count=0, "
                              "parse_msg=? WHERE id=?", ('正文为图片/版式异常，切出 %d 题，需OCR' % len(qs), rid))
                    stat['C真试卷→仍不行→scanned'] += 1
                    rec = {'id': rid, 'kind': kind, 'action': 'scanned', 'nq': len(qs)}
        if not dry:
            c.commit()
        log.write(json.dumps(rec, ensure_ascii=False) + '\n')
        log.flush()
    log.close()
    print('\n处置结果:')
    for k, v in stat.most_common():
        print('   %-22s %d' % (k, v))
    if not dry:
        print('\n物理化学独立卷现状:')
        for k, v in c.execute("select parse_status,count(*) from resources where stage='初中' and "
                              "subject in ('物理','化学') and dup_of is null group by 1 order by 2 desc"):
            print('   %-9s %5d' % (k, v))
    c.close()


if __name__ == '__main__':
    main()

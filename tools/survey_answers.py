# -*- coding: utf-8 -*-
"""无答案题库全面扫描：到底缺多少、缺在哪、每一块能怎么补

只读，不改库。输出分层统计 + 抽样，并留一份明细 CSV。

用法：python tools/survey_answers.py
"""
import csv
import json
import os
import re
import sqlite3
import sys
import time
from collections import Counter, defaultdict

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DB = os.path.join(ROOT, 'data', 'app.db')
OUT = os.path.join(ROOT, 'data', 'export')


def fp(stem, n=26):
    s = re.sub(r'【IMG:[^】]*】', '', stem or '')
    s = re.sub(r'^\s*(?:第)?\d{1,3}\s*[．.、,，)）:：]\s*', '', s)
    s = re.sub(r'[\s，。；：、．,.;:()（）\[\]【】“”"\'‘’—－\-]', '', s)
    return s[:n], len(s)


def opt_key(opts):
    try:
        arr = json.loads(opts) if opts else []
    except Exception:
        return ''
    if not isinstance(arr, list):
        return ''
    return '|'.join(re.sub(r'\s+', '', str(x)) for x in arr)


ANS_IN_ANALYSIS = re.compile(r'(?:答案|【答案】|答：)\s*[:：]?\s*([^\n]{1,40})')


def main():
    c = sqlite3.connect(DB, timeout=60)
    c.row_factory = sqlite3.Row
    t0 = time.time()

    tot_q = c.execute('SELECT COUNT(*) FROM questions').fetchone()[0]
    has = c.execute('SELECT COUNT(*) FROM questions WHERE has_answer=1').fetchone()[0]
    no = c.execute("""SELECT COUNT(*) FROM questions WHERE has_answer=0
                      AND length(stem)>10""").fetchone()[0]
    print('题库 %d 道：有答案 %d（%.0f%%），无答案 %d（%.0f%%）'
          % (tot_q, has, 100.0 * has / tot_q, no, 100.0 * no / tot_q))

    # ---- 卷维度
    print('\n== 按卷看')
    res = c.execute("""SELECT r.id, r.subject, r.grade, r.parse_status, r.text_len, r.answer_count,
                              r.question_count, r.parse_msg, r.category,
                              SUM(CASE WHEN q.has_answer=1 THEN 1 ELSE 0 END) n_has,
                              SUM(CASE WHEN q.has_answer=0 AND length(q.stem)>10 THEN 1 ELSE 0 END) n_no,
                              COUNT(q.id) n_all
                       FROM resources r LEFT JOIN questions q ON q.resource_id=r.id
                       WHERE r.dup_of IS NULL GROUP BY r.id""").fetchall()
    zero = [r for r in res if r['n_all'] and r['n_has'] == 0]
    part = [r for r in res if r['n_all'] and 0 < r['n_has'] < r['n_all']]
    full = [r for r in res if r['n_all'] and r['n_has'] == r['n_all']]
    empty = [r for r in res if not r['n_all']]
    print('  去重卷 %d 张：整卷有答案 %d（%.0f%%）、部分缺 %d（%.0f%%）、整卷无答案 %d（%.0f%%）、未解析出题 %d'
          % (len(res), len(full), 100.0 * len(full) / len(res), len(part),
             100.0 * len(part) / len(res), len(zero), 100.0 * len(zero) / len(res), len(empty)))

    # ---- 无答案题的学科/年级/题型
    rows = c.execute("""SELECT q.id, q.stem, q.qtype, q.options, q.answer, q.analysis, q.images,
                               q.cond_bad, q.resource_id, r.subject, r.grade, r.parse_status,
                               r.text_len, r.name, r.category
                        FROM questions q JOIN resources r ON r.id=q.resource_id
                        WHERE q.has_answer=0 AND length(q.stem)>10 AND r.dup_of IS NULL""").fetchall()
    print('\n== 无答案题 %d 道（去重卷内）' % len(rows))
    for label, key in (('学科', 'subject'), ('年级', 'grade'), ('题型', 'qtype')):
        cnt = Counter((r[key] or '未标') for r in rows)
        print('  %s：%s' % (label, '，'.join('%s %d' % (k, v) for k, v in cnt.most_common(6))))

    # ---- 可补性分层
    print('\n== 可补路径分层')

    # A. 同题副本已有答案：严格口径（题干指纹 + 题型 + 选项）
    answered = defaultdict(list)
    for r in c.execute("""SELECT id, stem, answer, qtype, options FROM questions
                          WHERE has_answer=1 AND COALESCE(answer,'')<>'' AND length(stem)>8"""):
        k, ln = fp(r['stem'])
        if len(k) < 12:
            continue
        opt = opt_key(r['options']) if (r['qtype'] or '') in ('choice', 'multi') else ''
        answered[(k, ln // 8, r['qtype'] or '', opt)].append((r['answer'] or '').strip())

    layer = Counter()
    samples = defaultdict(list)
    detail = []
    for r in rows:
        k, ln = fp(r['stem'])
        opt = opt_key(r['options']) if (r['qtype'] or '') in ('choice', 'multi') else ''
        cand = answered.get((k, ln // 8, r['qtype'] or '', opt)) if len(k) >= 12 else None
        tag = None
        if cand and len(set(cand)) == 1:
            tag = 'A_副本有唯一答案'
            layer['A_副本有唯一答案'] += 1
        elif cand and len(set(cand)) > 1:
            tag = 'A2_副本答案互相矛盾'
            layer['A2_副本答案互相矛盾'] += 1
        elif (r['analysis'] or '') and ANS_IN_ANALYSIS.search(r['analysis'] or ''):
            tag = 'B_解析文字里有答案'
            layer['B_解析文字里有答案'] += 1
        elif (r['images'] or '') and len(r['images'] or '') > 4:
            tag = 'C_答案是图片'
            layer['C_答案是图片'] += 1
        elif (r['text_len'] or 0) < 30:
            tag = 'D_原卷无文本层（扫描件）'
            layer['D_原卷无文本层（扫描件）'] += 1
        elif 'fail' in (r['parse_status'] or '').lower():
            tag = 'E_解析失败'
            layer['E_解析失败'] += 1
        else:
            tag = 'F_原卷本身没答案'
            layer['F_原卷本身没答案'] += 1
        if len(samples[tag]) < 3:
            samples[tag].append((r['id'], (r['stem'] or '')[:50], r['name'][:26] if r['name'] else ''))
        detail.append((r['id'], r['resource_id'], r['subject'], r['grade'], r['qtype'], tag,
                       (r['stem'] or '')[:60]))

    order = ['A_副本有唯一答案', 'A2_副本答案互相矛盾', 'B_解析文字里有答案', 'C_答案是图片',
             'D_原卷无文本层（扫描件）', 'E_解析失败', 'F_原卷本身没答案']
    for k in order:
        print('  %-22s %7d 道' % (k, layer.get(k, 0)))
        for s in samples.get(k, []):
            print('       例 #%s %s ｜ %s' % (s[0], s[1], s[2]))

    # ---- 卷的文本层情况
    print('\n== 整卷无答案的卷，原文有没有文本层')
    zl = Counter()
    for r in zero:
        if (r['text_len'] or 0) < 30:
            zl['扫描件/无文本层'] += 1
        elif 'fail' in (r['parse_status'] or '').lower():
            zl['解析失败'] += 1
        else:
            zl['有文本但没抓到答案'] += 1
    for k, v in zl.most_common():
        print('  %-18s %d 张' % (k, v))

    # ---- 留档
    os.makedirs(OUT, exist_ok=True)
    p = os.path.join(OUT, '无答案题分层_%s.csv' % time.strftime('%Y%m%d%H%M%S'))
    with open(p, 'w', newline='', encoding='utf-8-sig') as f:
        w = csv.writer(f)
        w.writerow(['question_id', 'resource_id', 'subject', 'grade', 'qtype', '分层', '题干前60字'])
        for d in detail:
            w.writerow(list(d))
    print('\n留档 %s（%d 条）' % (os.path.basename(p), len(detail)))
    print('用时 %.1fs' % (time.time() - t0))
    c.close()
    return 0


if __name__ == '__main__':
    sys.exit(main())

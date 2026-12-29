# -*- coding: utf-8 -*-
"""纯答案卷 v8：在 v7 基础上补两个漏网口子
1) 卷名结尾带标点（「…参考答案..pdf」去扩展名后仍是「参考答案.」）—— 先去尾随标点再判；
2) 卷名含「每日一练 / 作业」被 v7 连坐（731115「…每日一练参考答案.pdf」因此漏网）——
   这两个词只说明是资料类型，不说明「有题干」，不再作为否决项；
   「有答案 / 含答案」仍否决（那是完整试卷）。
判据同 v7 第二步：题干特征 <45%。"""
import argparse
import csv
import re
import sqlite3
import time

DB = r'E:\jin\netclass\data\app.db'
FEAT = ('下列', '如图', '求', '计算', '选择', '填空', '解答', '说法', '结论', '的是', '则', '若',
        '已知', '判断', '多少', '几', '写出', '（）', '（ ）', '()', '( )', '＝', '小明')
NEG = ('有答案', '含答案', '无答案', '附完整', '全套', '完整答案', '及答案', '答案及')
                                           # 完整试卷/题目卷的标记，出现即否决
JOIN = ('及', '带', '附', '含', '＋', '+', '和', '与', '有')
TAIL_PUNCT = re.compile(r'[ .．。·_\-—]+$')


def is_ans_meta(name):
    base = name or ''
    low = base.lower()
    for ext in ('.pdf', '.docx', '.doc'):
        if low.endswith(ext):
            base = base[:-len(ext)]
            break
    base = TAIL_PUNCT.sub('', base.strip())
    if any(k in base for k in NEG):
        return False
    if base.startswith('【答案】'):
        return True
    for tail in ('答案）', '答案)', '答案'):
        if base.endswith(tail):
            head = base[:-len(tail)].rstrip()
            if head.endswith('参考'):
                inner = head[:-2].rstrip()
                if inner and inner[-1] in JOIN:
                    return False
            if head and head[-1] in JOIN:
                return False
            return True
    return False


def has_stem(s):
    s = s or ''
    if len(s) >= 30:
        return True
    return any(k in s for k in FEAT)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--apply', action='store_true')
    a = ap.parse_args()
    con = sqlite3.connect(DB, timeout=180)
    con.row_factory = sqlite3.Row
    con.execute('PRAGMA busy_timeout=180000')

    cand = []
    for r in con.execute('SELECT id, name FROM resources'):
        if is_ans_meta(r['name']):
            n = con.execute('SELECT COUNT(*) FROM questions WHERE resource_id=?', (r['id'],)).fetchone()[0]
            if n >= 3:
                cand.append((r['id'], r['name'], n))
    print('卷名相符的答案文件 %d 卷' % len(cand))

    verdict = []
    for rid, name, n in cand:
        rows = con.execute('SELECT stem, pickable FROM questions WHERE resource_id=?', (rid,)).fetchall()
        ok = sum(1 for r in rows if has_stem(r['stem']))
        p = sum(1 for r in rows if r['pickable'])
        okr = ok / n if n else 0
        verdict.append({'rid': rid, 'name': name, 'n': n, 'ok': ok, 'okr': okr, 'p': p,
                        'bad': okr < 0.45})

    bad = [v for v in verdict if v['bad']]
    print('\n确认纯答案卷 %d 卷，题 %d，池内 %d' % (len(bad), sum(v['n'] for v in bad), sum(v['p'] for v in bad)))
    for v in bad:
        print('  %s 有题干 %3.0f%% p=%d/%d %r' % (v['rid'], v['okr'] * 100, v['p'], v['n'], v['name'][:55]))
    print('\n卷名像答案但题干完整、保留 %d 卷' % len([v for v in verdict if not v['bad']]))

    ts = time.strftime('%Y%m%d_%H%M%S')
    out = r'E:\jin\netclass\data\export\纯答案卷_识别v8_%s.csv' % ts
    with open(out, 'w', newline='', encoding='utf-8-sig') as f:
        w = csv.writer(f)
        w.writerow(['卷id', '卷名', '题数', '有题干数', '有题干占比', '池内题数', '判定'])
        for v in verdict:
            w.writerow([v['rid'], v['name'], v['n'], v['ok'], '%.0f%%' % (v['okr'] * 100), v['p'],
                        '纯答案卷' if v['bad'] else '保留'])
    print('清单:', out)

    if not a.apply:
        print('（未写库；加 --apply 执行）')
        return
    now = time.strftime('%Y-%m-%d %H:%M:%S')
    flagged = outpool = 0
    for v in bad:
        qids = [(r[0], r[1]) for r in con.execute(
            'SELECT id, resource_id FROM questions WHERE resource_id=?', (v['rid'],))]
        con.executemany("""INSERT INTO quality_flags(qid,rid,flag,sev,detail,detected_at,source,active)
                           VALUES(?,?,?,?,?,?,?,1)
                           ON CONFLICT(qid,flag) DO UPDATE SET
                             detail=excluded.detail, detected_at=excluded.detected_at,
                             source=excluded.source, active=1""",
                        [(q, rid, 'ans_paper', 1, '整卷题干缺失、仅存答案与解析', now, 'ansonly')
                         for q, rid in qids])
        cur = con.execute('UPDATE questions SET pickable=0 WHERE resource_id=? AND pickable=1', (v['rid'],))
        flagged += len(qids)
        outpool += cur.rowcount
    con.commit()
    print('标 ans_paper %d 题，出池 %d 题' % (flagged, outpool))
    print('现池内', con.execute('SELECT SUM(pickable) FROM questions').fetchone()[0])


if __name__ == '__main__':
    main()

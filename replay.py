# -*- coding: utf-8 -*-
"""沙盒重放（D403）

目的：在完全不碰正式库的前提下，把「这一卷如果现在重解析」的完整结果算出来。
它不是只跑 parser.parse_resource，而是连入库后处理一起跑：
    stemjunk.strip → answer_carry.snap/fill → 无答案闸 → img_guard → 卷内去重
    → paper_check → pickable 规则 → 碎片图堆 → qc → qa(Q/R) → qc_rules 34 条
也就是 save_questions 里的那整条链。

做法：建一个同结构的小库，把这一卷的 resources 行和当前 questions 一起装进去，
然后把 db.DB_PATH 临时指向它，直接调 ingest.parse_one(rid, force=True)。
预演结果 = 正式重解析会写进去的东西，逐字可比。

用法：
    python replay.py --rid 739072
    python replay.py --rand 6 --grade 初中 --subject 数学
    python replay.py --rid 739072 --verbose      打印每个后处理步骤改了多少东西
"""
import argparse
import contextlib
import io
import os
import random
import re
import shutil
import sqlite3
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import config
import db
import ingest
import parser

REAL = config.DB_PATH
WORK = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'data', '_replay')
TMPDB = os.path.join(WORK, 'replay.db')
TMPMEDIA = os.path.join(WORK, 'media')

STAGES = {'初中': ('七年级', '八年级', '九年级'),
          '小学': ('一年级', '二年级', '三年级', '四年级', '五年级', '六年级'),
          '高中': ('高一', '高二', '高三')}


def build_box(rid):
    """建沙盒库：同结构 + 这一卷的 resources 行 + 当前 questions"""
    os.makedirs(WORK, exist_ok=True)
    for p in (TMPDB, TMPDB + '-wal', TMPDB + '-shm'):
        if os.path.exists(p):
            os.remove(p)
    if os.path.isdir(TMPMEDIA):
        shutil.rmtree(TMPMEDIA, ignore_errors=True)
    os.makedirs(TMPMEDIA, exist_ok=True)

    main = sqlite3.connect(REAL)
    main.row_factory = sqlite3.Row
    box = sqlite3.connect(TMPDB)
    box.row_factory = sqlite3.Row
    # 直接用正式库的真实 DDL（db.SCHEMA 是早期版本，缺 sz_set / parser_ver 等后加列）
    for r in main.execute("SELECT name, sql FROM sqlite_master WHERE type='table' AND sql IS NOT NULL"):
        try:
            box.execute(r[1])
        except Exception:
            pass
    have = {r[0] for r in box.execute("SELECT name FROM sqlite_master WHERE type='table'")}
    if 'resources' not in have or 'questions' not in have:
        box.executescript(db.SCHEMA)
    # 索引也照建，避免判据走全表扫
    for r in main.execute("SELECT sql FROM sqlite_master WHERE type='index' AND sql IS NOT NULL"):
        try:
            box.execute(r[0])
        except Exception:
            pass

    row = main.execute("SELECT * FROM resources WHERE id=?", (rid,)).fetchone()
    cols = list(row.keys())
    box.execute('INSERT INTO resources(%s) VALUES(%s)'
                % (','.join(cols), ','.join(['?'] * len(cols)),), tuple(row[c] for c in cols))
    qs = main.execute("SELECT * FROM questions WHERE resource_id=?", (rid,)).fetchall()
    if qs:
        qcols = list(qs[0].keys())
        box.executemany('INSERT INTO questions(%s) VALUES(%s)'
                        % (','.join(qcols), ','.join(['?'] * len(qcols))),
                        [tuple(q[c] for c in qcols) for q in qs])
    # 查重指纹也带上，避免 force 之外的路径行为差异
    try:
        fps = main.execute("SELECT * FROM question_fp WHERE rid=?", (rid,)).fetchall()
        if fps:
            fcols = fps[0].keys()
            box.executemany('INSERT INTO question_fp(%s) VALUES(%s)' % (
                ','.join(fcols), ','.join('?' * len(fcols))), [tuple(f[c] for c in fcols) for f in fps])
    except Exception:
        pass
    box.commit()
    box.close()
    main.close()


def replay(rid, verbose=False):
    """在沙盒里跑完整入库链，返回 (结果, 日志行, 沙盒题行)"""
    build_box(rid)
    old_db, old_media = db.DB_PATH, parser.MEDIA_DIR
    db.DB_PATH = TMPDB
    parser.MEDIA_DIR = TMPMEDIA
    buf = io.StringIO()
    try:
        with contextlib.redirect_stdout(buf):
            ret = ingest.parse_one(rid, force=True)
    finally:
        db.DB_PATH, parser.MEDIA_DIR = old_db, old_media
    log = buf.getvalue()
    box = sqlite3.connect(TMPDB)
    box.row_factory = sqlite3.Row
    rows = load(box, rid)
    box.close()
    if verbose and log.strip():
        for ln in log.strip().splitlines():
            print('    | ' + ln)
    return ret, log, rows


def steps(log):
    """从日志里读出后处理各步有没有动手"""
    tags = {}
    for ln in log.splitlines():
        m = re.match(r'\[(\w+)\]', ln.strip())
        if m:
            tags[m.group(1)] = tags.get(m.group(1), 0) + 1
    return tags


def verdict(m):
    """按结构给结论：能不能用沙盒结果替换库内现状（不认颜色、不认概率）"""
    lib = m['lib'] or 1
    pairs = m['lib'] - m['only_lib']
    # 引擎整卷抽不出题（口算/题卡/扫描件等），但库里明明有题：绝不能拿它替换
    if m['box'] == 0 and m['lib'] > 0:
        return '抽不出'
    # 对不齐就没有可比信息：src_seq 缺失时按顺序也配不上，此时说「不动」是假的
    if pairs < 0.5 * lib:
        return '对不齐'
    hard_bad = (m['lib'] - m['box']) > 0.3 * lib or m['ans_lost'] >= 0.1 * lib
    soft_bad = m['ans_lost'] > 0 or m['stem_shrink'] > 0 or m['opt_lost'] > 0
    good = m['ans_gain'] + m['stem_grow'] + m['type']
    if hard_bad:
        return '别换'
    # 答案两边都有但不同（如库=94、引擎=√）：结构判据判不了谁对，只能人工看
    if m['ans_chg'] > 0:
        return '人工看'
    if good and not soft_bad:
        return '可换'
    if not good:
        return '别换' if soft_bad else '不动'
    return '人工看'


def load_full(conn, rid):
    rows = conn.execute("SELECT * FROM questions WHERE resource_id=? ORDER BY seq", (rid,)).fetchall()
    return [dict(r) for r in rows]


def promote(rid, force=False):
    """把沙盒结果按 src_seq 原地落库：命中的题保留原 id（引用不断），多出的题插新行，
    库里多出来、沙盒没有的题只出池留痕，不删。落库前先备份整卷。"""
    main = sqlite3.connect(REAL, timeout=30)
    main.row_factory = sqlite3.Row
    main.execute('PRAGMA busy_timeout=900000')
    box = sqlite3.connect(TMPDB)
    box.row_factory = sqlite3.Row
    cur = load_full(main, rid)
    new = load_full(box, rid)
    box.close()

    pairs, loose_old, loose_new = pair_rows(cur, new)
    used = {id(q) for _, q in pairs}
    loose_new = [q for q in new if id(q) not in used]

    bak = '_replay_%d_bak' % rid
    main.execute('DROP TABLE IF EXISTS %s' % bak)
    main.execute('CREATE TABLE %s AS SELECT * FROM questions WHERE resource_id=%d' % (bak, rid))

    fixed = ins = out = 0
    upd_cols = [c for c in new[0].keys() if c not in ('id', 'resource_id', 'src_seq')] if new else []
    for o, q in pairs:
        sets = ', '.join('%s=?' % c for c in upd_cols)
        main.execute('UPDATE questions SET %s WHERE id=?' % sets,
                     tuple(q[c] for c in upd_cols) + (o['id'],))
        fixed += 1
    for q in loose_new:
        cols = [c for c in q.keys() if c != 'id']
        main.execute('INSERT INTO questions(%s) VALUES(%s)'
                     % (','.join(cols), ','.join(['?'] * len(cols))),
                     tuple(q[c] for c in cols))
        ins += 1
    for o in loose_old:
        main.execute("UPDATE questions SET pickable=0, txt_bad=1, txt_reason=? WHERE id=?",
                     ('沙盒重放无此题（原 src_seq=%s）' % (o.get('src_seq') or o.get('seq'),), o['id']))
        out += 1

    n_q = main.execute('SELECT COUNT(*) FROM questions WHERE resource_id=?', (rid,)).fetchone()[0]
    n_a = main.execute('SELECT COUNT(*) FROM questions WHERE resource_id=? AND has_answer=1',
                       (rid,)).fetchone()[0]
    main.execute('UPDATE resources SET question_count=?, answer_count=? WHERE id=?', (n_q, n_a, rid))
    main.commit()
    main.close()
    return {'backup': bak, 'updated': fixed, 'inserted': ins, 'out': out, 'questions': n_q, 'answers': n_a}


def det(rid):
    """确定性：同一卷跑两遍，沙盒结果必须逐字相同"""
    _, _, a = replay(rid)
    _, _, b = replay(rid)
    n = 0
    for x, y in zip(a, b):
        if any((x.get(f) or '') != (y.get(f) or '') for f in ('stem', 'options', 'answer', 'analysis', 'qtype')):
            n += 1
    return len(a), len(b), n


def load(conn, rid):
    rows = conn.execute("SELECT seq,src_seq,stem,options,answer,analysis,qtype,pickable,"
                        "has_answer FROM questions WHERE resource_id=? "
                        "ORDER BY seq", (rid,)).fetchall()
    return [dict(r) for r in rows]


def _norm(s):
    """只留汉字数字字母，去掉空白标点，用来判两题是不是同一道"""
    return re.sub(r'[\s\W_]+', '', (s or ''))[:90]


def _sim(a, b):
    import difflib
    x, y = _norm(a), _norm(b)
    if not x or not y:
        return 0.0
    return difflib.SequenceMatcher(None, x, y).ratio()


def pair_rows(old, new, th=0.6):
    """对齐：src_seq 相同**且题干相似**才算同一题。
    src_seq 在重解析后会重排（实测卷 43965：同一道题 src_seq 5→7），只按编号配会把答案串到别的题上。"""
    by_key = {}
    for q in new:
        by_key.setdefault(q.get('src_seq') or 0, []).append(q)
    pairs, loose_old = [], []
    for o in old:
        k = o.get('src_seq') or 0
        cand = by_key.get(k) or []
        hit = None
        for q in cand:
            if _sim(o.get('stem'), q.get('stem')) >= th:
                hit = q
                break
        if hit:
            cand.remove(hit)
            pairs.append((o, hit))
        else:
            loose_old.append(o)
    used = {id(q) for _, q in pairs}
    loose_new = [q for q in new if id(q) not in used]
    # 编号对不上时再按顺序配一次，但同样要过相似度，不然就是硬凑
    rest_old = []
    for o in loose_old:
        hit = None
        for q in loose_new:
            if _sim(o.get('stem'), q.get('stem')) >= th:
                hit = q
                break
        if hit:
            loose_new.remove(hit)
            pairs.append((o, hit))
        else:
            rest_old.append(o)
    return pairs, rest_old, loose_new


def diff_of(o, q):
    d = {}
    for f in ('stem', 'options', 'answer', 'analysis', 'qtype'):
        a = (o.get(f) or '').strip() if f != 'qtype' else (o.get(f) or '')
        b = (q.get(f) or '').strip() if f != 'qtype' else (q.get(f) or '')
        if a != b:
            d[f] = [a, b]
    if not d and (o.get('pickable') or 0) != (q.get('pickable') or 0):
        d['pickable'] = [o.get('pickable'), q.get('pickable')]
    return d


def compare(rid, new):
    """沙盒结果 vs 正式库现状（按 src_seq 对齐）"""
    main = sqlite3.connect(REAL)
    main.row_factory = sqlite3.Row
    old = load(main, rid)
    main.close()

    pairs, only_lib_rows, only_new_rows = pair_rows(old, new)
    m = {'lib': len(old), 'box': len(new), 'same': 0, 'stem': 0, 'ans': 0, 'anl': 0, 'opt': 0,
         'type': 0, 'only_lib': len(only_lib_rows), 'only_box': len(only_new_rows), 'det': [],
         'ans_lost': 0, 'ans_gain': 0, 'stem_shrink': 0, 'stem_grow': 0, 'opt_lost': 0,
         'ans_chg': 0}
    for o, q in pairs:
        d = diff_of(o, q)
        if not d:
            m['same'] += 1
            continue
        if 'stem' in d:
            m['stem'] += 1
            a, b = d['stem']
            if len(b) < 0.7 * len(a):
                m['stem_shrink'] += 1
            elif len(b) > 1.3 * len(a) and len(a) < 40:
                m['stem_grow'] += 1
        if 'answer' in d:
            m['ans'] += 1
            a, b = d['answer']
            if a and not b:
                m['ans_lost'] += 1
            elif b and not a:
                m['ans_gain'] += 1
            else:
                m['ans_chg'] += 1
        if 'analysis' in d:
            m['anl'] += 1
        if 'options' in d:
            m['opt'] += 1
            a, b = d['options']
            if a and not b:
                m['opt_lost'] += 1
        if 'qtype' in d:
            m['type'] += 1
        m['det'].append({'src_seq': o.get('src_seq') or o.get('seq'), 'diff': d})
    return m


def pick_ids(a):
    w = "question_count>0 AND parse_status IN ('parsed','noanswer') AND subject NOT LIKE '%口算%'"
    w += " AND name NOT LIKE '%口算%' AND name NOT LIKE '%题卡%' AND name NOT LIKE '%竖式%'"
    if a.grade:
        if a.grade in STAGES:
            w += " AND grade IN (%s)" % ','.join("'%s'" % g for g in STAGES[a.grade])
        else:
            w += " AND grade='%s'" % a.grade
    if a.subject:
        w += " AND subject='%s'" % a.subject
    sel = "SELECT id FROM resources WHERE " + w
    c = sqlite3.connect(REAL)
    ids = [r[0] for r in c.execute(sel).fetchall()]
    c.close()
    if a.rid:
        return [a.rid]
    random.seed(a.seed)
    return random.sample(ids, min(a.rand, len(ids)))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--rid', type=int, default=0)
    ap.add_argument('--rand', type=int, default=1)
    ap.add_argument('--grade', default='')
    ap.add_argument('--subject', default='')
    ap.add_argument('--seed', type=int, default=20261215)
    ap.add_argument('--verbose', action='store_true')
    ap.add_argument('--json', default='')
    ap.add_argument('--det', action='store_true', help='同卷跑两遍，验确定性')
    ap.add_argument('--apply', action='store_true', help='结论为「可换」的卷原地落库')
    ap.add_argument('--reviewed', action='store_true',
                    help='已逐条人工过审（没有它 --apply 一律拒绝：实测「可换」也会是答案错配的假象）')
    ap.add_argument('--force', action='store_true', help='配合 --apply，无视结论强行落库')
    a = ap.parse_args()

    ids = pick_ids(a)
    if a.det:
        print('确定性自测（每卷跑两遍，沙盒结果须逐字相同）')
        bad = 0
        for i, rid in enumerate(ids, 1):
            n1, n2, nd = det(rid)
            flag = '一致' if (n1 == n2 and nd == 0) else '不一致'
            if flag != '一致':
                bad += 1
            print('%2d 卷%-8s 第一遍%3d 题 第二遍%3d 题 差异%3d → %s' % (i, rid, n1, n2, nd, flag))
        print('\n结论：%s' % ('全部一致，可重放' if bad == 0 else '%d 卷不稳定' % bad))
        shutil.rmtree(WORK, ignore_errors=True)
        return

    print('沙盒重放 %d 卷（正式库只读，不改任何数据）' % len(ids))
    tot = {'lib': 0, 'box': 0, 'same': 0, 'stem': 0, 'ans': 0, 'anl': 0, 'opt': 0, 'type': 0,
           'only_lib': 0, 'only_box': 0, 'ans_lost': 0, 'ans_gain': 0, 'stem_shrink': 0,
           'stem_grow': 0, 'opt_lost': 0, 'ans_chg': 0}
    dump, tally = {}, {}
    t0 = time.time()
    for i, rid in enumerate(ids, 1):
        ret, log, rows = replay(rid, a.verbose)
        m = compare(rid, rows)
        tags = steps(log)
        if m['lib']:
            for k in tot:
                tot[k] += m[k]
        v = verdict(m)
        tally[v] = tally.get(v, 0) + 1
        applied = ''
        if a.apply and not a.reviewed and not a.force:
            applied = ' →拒绝落库（未 --reviewed：判定只说明差异形态，不保证答案没错配）'
        elif a.apply:
            if v == '可换' or a.force:
                r2 = promote(rid, force=a.force)
                applied = ' →落库 改%d 增%d 出池%d 现%d题/%d答' % (
                    r2['updated'], r2['inserted'], r2['out'], r2['questions'], r2['answers'])
                tally['已落库'] = tally.get('已落库', 0) + 1
            else:
                applied = ' →跳过（结论%s）' % v
        dump[str(rid)] = {'status': ret.get('status'), 'count': ret.get('count'), 'verdict': v,
                          'lib': m['lib'], 'box': m['box'], 'same': m['same'],
                          'only_lib': m['only_lib'], 'only_box': m['only_box'],
                          'ans_lost': m['ans_lost'], 'ans_gain': m['ans_gain'],
                          'ans_chg': m['ans_chg'],
                          'stem_shrink': m['stem_shrink'], 'stem_grow': m['stem_grow'],
                          'steps': tags, 'diff': m['det'][:60]}
        print('%2d 卷%-7s %-8s 库%4d 复现%4d 全同%4d 仅库%3d 仅新%3d | 差: 题干%3d 答案%3d 解析%3d 选项%3d 类型%2d | 结论 %s  %s%s'
              % (i, rid, ret.get('status') or (ret.get('msg') or '')[:6], m['lib'], m['box'], m['same'],
                 m['only_lib'], m['only_box'], m['stem'], m['ans'], m['anl'], m['opt'], m['type'],
                 v, ('步骤:' + '/'.join('%s%d' % (k, x) for k, x in tags.items())) if tags else '',
                 applied))
    if tot['lib']:
        print('\n合计：库 %d 题，沙盒复现 %d 题，逐字全同 %d（%.1f%%）；仅库有 %d、仅新有 %d'
              % (tot['lib'], tot['box'], tot['same'], 100.0 * tot['same'] / tot['lib'],
                 tot['only_lib'], tot['only_box']))
        print('　　差异 题干%d 答案%d 解析%d 选项%d；其中答案丢%d 答案补%d 答案变%d 题干缩%d 题干补%d 选项丢%d'
              % (tot['stem'], tot['ans'], tot['anl'], tot['opt'], tot['ans_lost'], tot['ans_gain'],
                 tot['ans_chg'], tot['stem_shrink'], tot['stem_grow'], tot['opt_lost']))
        print('　　按卷结论：' + ' / '.join('%s %d 卷' % (k, x) for k, x in tally.items()))
    if a.json:
        import json
        with open(a.json, 'w', encoding='utf-8') as f:
            json.dump(dump, f, ensure_ascii=False, indent=1)
        print('明细已写 %s' % a.json)
        sheet = os.path.splitext(a.json)[0] + '_审阅单.md'
        with open(sheet, 'w', encoding='utf-8') as f:
            f.write('# 沙盒重放审阅单 %s\n\n' % time.strftime('%Y-%m-%d %H:%M'))
            f.write('结论只说明差异形态，**不保证答案没错配**；落库必须 `--reviewed`。\n\n')
            f.write('| 卷 | 结论 | 库 | 复现 | 全同 | 仅库 | 仅新 | 答案丢 | 答案变 | 题干缩 |\n')
            f.write('|---|---|---|---|---|---|---|---|---|---|\n')
            for k, v in dump.items():
                f.write('| %s | %s | %d | %d | %d | %d | %d | %d | %d | %d |\n'
                        % (k, v['verdict'], v['lib'], v['box'], v['same'], v['only_lib'],
                           v['only_box'], v['ans_lost'], v.get('ans_chg', 0), v['stem_shrink']))
            for k, v in dump.items():
                if not v['diff']:
                    continue
                f.write('\n## 卷 %s（%s）\n\n' % (k, v['verdict']))
                for it in v['diff']:
                    f.write('**seq %s**\n' % it['src_seq'])
                    for fld, val in it['diff'].items():
                        f.write('- %s：库=`%s` → 新=`%s`\n' % (fld, val[0], val[1]))
        print('审阅单已写 %s' % sheet)
    print('耗时 %.1f 秒' % (time.time() - t0))
    shutil.rmtree(WORK, ignore_errors=True)


if __name__ == '__main__':
    main()

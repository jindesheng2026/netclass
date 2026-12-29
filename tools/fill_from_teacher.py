# -*- coding: utf-8 -*-
"""用同目录的「教师版／解析版」给已入库的「学生版／原卷版」补答案与解析。

只 UPDATE answer / analysis / has_answer，不动 stem、options、images ——
库里的题干和配图已经人工修过多轮，重解析会把这些修复冲掉。

用法：
  python tools/fill_from_teacher.py dry [数量]
  python tools/fill_from_teacher.py run [数量]

产出：data/配对补解析_清单.csv、data/配对补解析_未配上.csv
备份：data/_pair_bak.json（写入前的 answer/analysis 原值）
"""
import csv
import json
import os
import re
import shutil
import sys
import threading

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
os.chdir(ROOT)

import db                      # noqa: E402
import parser                  # noqa: E402
import textkit                 # noqa: E402

TMP = os.path.join(ROOT, 'data', '_pair_tmp')
PAIRS = (('（学生版）', '（教师版）'), ('(学生版)', '(教师版)'), ('学生版', '教师版'),
         ('（原卷版）', '（解析版）'), ('(原卷版)', '(解析版)'), ('原卷版', '解析版'))


def partner(path):
    """同目录下找配套的教师版/解析版"""
    d, fn = os.path.split(path)
    if not os.path.isdir(d):
        return None
    files = os.listdir(d)
    for a, b in PAIRS:
        if a not in fn:
            continue
        cand = fn.replace(a, b)
        if cand in files:
            return os.path.join(d, cand)
        key = re.sub(r'[\s_（）()]', '', cand)
        for f in files:
            if re.sub(r'[\s_（）()]', '', f) == key:
                return os.path.join(d, f)
    return None


def norm(s):
    return re.sub(r'\s+', '', s or '')


def key_of(stem):
    s = re.sub(r'【IMG[^】]*】', '', stem or '')
    s = norm(s)
    return s[:16] if len(s) >= 16 else s


def parse_doc(path, rid, tag):
    """解析一份 docx，返回题目列表（题干/答案/解析）"""
    media = os.path.join(TMP, str(rid) + tag)
    os.makedirs(media, exist_ok=True)
    try:
        lines, _imgs = textkit.extract_text_lines(path, media, 'p%s%s' % (rid, tag))
        textkit.convert_wmf_to_png(media)
        qs = parser.try_multi_set(lines, subject='数学')
        if qs is None:
            qs = parser.parse_lines(lines, subject='数学')
        return qs or []
    except Exception:
        return []


def plan(limit=0):
    rows = db.qall("""
        SELECT q.resource_id AS rid, COUNT(*) AS n, r.name, r.path
        FROM questions q JOIN resources r ON r.id = q.resource_id
        WHERE q.answer LIKE '%见解析%'
          AND (q.analysis IS NULL OR TRIM(q.analysis) = '')
        GROUP BY q.resource_id ORDER BY n DESC""")
    if limit:
        rows = rows[:limit]
    csv_rows, miss, full = [], [], {}
    done = 0
    for row in rows:
        p = partner(row['path'])
        if not p:
            miss.append({'rid': row['rid'], 'name': row['name'], 'why': '同目录没有教师版/解析版'})
            continue
        box = {}

        def work():
            try:
                box['t'] = parse_doc(p, row['rid'], 't')
            except Exception as e:
                box['e'] = e

        th = threading.Thread(target=work, daemon=True)
        th.start()
        th.join(200)
        if 'e' in box or 't' not in box:
            miss.append({'rid': row['rid'], 'name': row['name'], 'why': '教师版解析失败/超时'})
            continue
        tqs = box['t']
        if len(tqs) < 3:
            miss.append({'rid': row['rid'], 'name': row['name'], 'why': '教师版只解出 %d 题' % len(tqs)})
            continue
        # 库里这一卷的题
        mine = db.qall("""SELECT id, seq, stem FROM questions WHERE resource_id=?
                          AND answer LIKE '%见解析%'
                          AND (analysis IS NULL OR TRIM(analysis)='') ORDER BY seq""", (row['rid'],))
        used, got, got_ana = set(), 0, 0
        for q in mine:
            k = key_of(q['stem'])
            if len(k) < 8:
                continue
            hit = None
            for i, t in enumerate(tqs):
                if i in used:
                    continue
                if key_of(t.get('stem'))[:len(k)] == k:
                    hit = i
                    break
            if hit is None:
                continue
            used.add(hit)
            t = tqs[hit]
            ana = (t.get('analysis') or '').strip()
            ans = (t.get('answer') or '').strip()
            if not ana and not ans:
                continue
            if ana:
                got_ana += 1
            got += 1
            full[str(q['id'])] = {'answer': ans, 'analysis': ana}
            csv_rows.append({'qid': q['id'], 'rid': row['rid'], 'seq': q['seq'],
                             'name': row['name'][:60], '取到答案': 'Y' if ans else 'N',
                             '取到解析': 'Y' if len(ana) >= 20 else 'N',
                             '新答案': ans[:60], '新解析': ana[:60]})
        done += 1
        print('  %-50s 库内待补 %2d，配上 %2d（其中有解析 %2d）'
              % (row['name'][:50], len(mine), got, got_ana), flush=True)
        if done % 50 == 0:
            print('---- 已处理 %d 卷 ----' % done, flush=True)
    with open(os.path.join(ROOT, 'data', '配对补解析_清单.csv'), 'w', newline='', encoding='utf-8-sig') as f:
        w = csv.DictWriter(f, fieldnames=['qid', 'rid', 'seq', 'name', '取到答案', '取到解析', '新答案', '新解析'])
        w.writeheader()
        w.writerows(csv_rows)
    with open(os.path.join(ROOT, 'data', '配对补解析_未配上.csv'), 'w', newline='', encoding='utf-8-sig') as f:
        w = csv.DictWriter(f, fieldnames=['rid', 'name', 'why'])
        w.writeheader()
        w.writerows(miss)
    json.dump(full, open(os.path.join(ROOT, 'data', '_pair_full.json'), 'w', encoding='utf-8'),
              ensure_ascii=False)
    print('可补题数 %d（其中有解析 %d），配不上的卷 %d，清单已出'
          % (len(csv_rows), sum(1 for r in csv_rows if r['取到解析'] == 'Y'), len(miss)), flush=True)


def apply_changes():
    path = os.path.join(ROOT, 'data', '配对补解析_清单.csv')
    with open(path, encoding='utf-8-sig') as f:
        rows = list(csv.DictReader(f))
    bak, n, na = [], 0, 0
    for r in rows:
        qid = int(r['qid'])
        cur = db.q1("SELECT answer, analysis, has_answer FROM questions WHERE id=?", (qid,))
        if not cur:
            continue
        bak.append({'id': qid, 'answer': cur['answer'], 'analysis': cur['analysis'],
                    'has_answer': cur['has_answer']})
    json.dump(bak, open(os.path.join(ROOT, 'data', '_pair_bak.json'), 'w', encoding='utf-8'),
              ensure_ascii=False)
    # 真正的长文本不在 csv 里（只存了前 60 字），写入时按 qid 重新取：csv 只作索引，
    # 内容用 plan 阶段的临时文件
    full = {}
    fp = os.path.join(ROOT, 'data', '_pair_full.json')
    if os.path.exists(fp):
        full = {int(k): v for k, v in json.load(open(fp, encoding='utf-8')).items()}
    for r in rows:
        qid = int(r['qid'])
        item = full.get(qid)
        if not item:
            continue
        ans = (item.get('answer') or '').strip()
        ana = (item.get('analysis') or '').strip()
        if not ans and not ana:
            continue
        sets, args = [], []
        if ana:
            sets.append('analysis=?')
            args.append(ana)
        if ans and '见解析' not in ans:
            sets.append('answer=?')
            args.append(ans)
        if not sets:
            continue
        sets.append('has_answer=1')
        args.append(qid)
        db.execute('UPDATE questions SET %s WHERE id=?' % ','.join(sets), args)
        n += 1
        if ana:
            na += 1
    print('写入 %d 题，其中带解析 %d 题；原值备份 data/_pair_bak.json' % (n, na))


if __name__ == '__main__':
    mode = sys.argv[1] if len(sys.argv) > 1 else 'dry'
    lim = int(sys.argv[2]) if len(sys.argv) > 2 else 0
    try:
        if mode == 'run':
            apply_changes()
        else:
            plan(lim)
    finally:
        shutil.rmtree(TMP, ignore_errors=True)

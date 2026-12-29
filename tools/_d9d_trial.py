# -*- coding: utf-8 -*-
"""试点：新抽取层 vs 库内旧文本，看裸数字（拍平指数）减少多少
只在临时目录跑，不写库"""
import os, re, sys, json, sqlite3, tempfile, shutil
BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, BASE)
import textkit, parser

con = sqlite3.connect(os.path.join(BASE, 'data', 'app.db'))
cur = con.cursor()
# 从台账取 6 个不同卷
import csv
rows = list(csv.DictReader(open(os.path.join(BASE, 'data', 'export', 'D9C_选项指数丢失台账_20261210.csv'), encoding='utf-8-sig')))
seen, picks = set(), []
for r in rows:
    if r['rid'] in seen:
        continue
    seen.add(r['rid'])
    picks.append(int(r['rid']))
    if len(picks) >= 6:
        break

SUP1 = re.compile(r'(?<![A-Za-z0-9.])[xynabcmptk]([0-9]{1,3})(?![0-9A-Za-z])')
SUP2 = re.compile(r'(?<![A-Za-z0-9.])[1-9]([0-9])(?=[a-zA-Z])')

def bare_nums(opts):
    n = 0
    for o in opts:
        t = re.sub(r'【IMG:[^】]*】', '', o or '')
        n += len(SUP1.findall(t)) + len(SUP2.findall(t))
    return n

tmp_root = os.path.join(BASE, 'data', 'export', '_d9d_tmp')
for rid in picks:
    r = cur.execute("SELECT name, path, unit FROM resources WHERE id=?", (rid,)).fetchone()
    if not r or not os.path.exists(r[1]):
        print(rid, '原文件缺失，跳过'); continue
    old = cur.execute("SELECT options FROM questions WHERE resource_id=? AND qtype IN ('choice','multi')", (rid,)).fetchall()
    old_n = sum(bare_nums(json.loads(o[0] or '[]')) for o in old)
    md = os.path.join(tmp_root, str(rid))
    shutil.rmtree(md, ignore_errors=True)
    os.makedirs(md, exist_ok=True)
    try:
        lines, _ = textkit.extract_text_lines(r[1], md, 'p%d' % rid)
        qs = parser.parse_lines(lines, unit_hint=r[2] or '', subject='数学')
    except Exception as e:
        print(rid, '抽取失败', e); continue
    new_n = 0
    for q in qs:
        if q.get('qtype') in ('choice', 'multi'):
            new_n += bare_nums(list(q.get('options') or []))
    print('rid=%-7s %-38s 旧题 %3d/裸数字 %3d  ->  新题 %3d/裸数字 %3d' % (
        rid, (r[0] or '')[:38], len(old), old_n, len(qs), new_n))
shutil.rmtree(tmp_root, ignore_errors=True)
con.close()

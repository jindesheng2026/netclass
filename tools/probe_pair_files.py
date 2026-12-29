# -*- coding: utf-8 -*-
"""统计：整卷无答案的目标卷，同目录的『答案版』文件有多少已经入库、多少还没入库"""
import os
import re
import sqlite3

ROOT = r'E:\jin\netclass'
DB = os.path.join(ROOT, 'data', 'app.db')

c = sqlite3.connect(DB)
c.row_factory = sqlite3.Row

# 整卷无答案候选
targets = c.execute("""SELECT r.id,r.name,r.path,r.grade,r.subject
    FROM resources r
    WHERE r.dup_of IS NULL AND r.question_count>=8
      AND COALESCE(r.answer_count,0)=0
      AND r.ext IN ('.doc','.docx','.pdf')""").fetchall()
print('整卷无答案候选 %d' % len(targets))

# 全库 path -> (id, question_count, answer_count, parse_status)
lib = {}
for r in c.execute("SELECT id,path,question_count,answer_count,parse_status,name FROM resources WHERE dup_of IS NULL"):
    lib[(r['path'] or '').lower()] = r

ANSWER_HINT = re.compile(r'(答案|解析|answer|参考答案|试卷答案)')


def key_of(name):
    stem = os.path.splitext(os.path.basename(name))[0]
    stem = ANSWER_HINT.sub('', stem)
    stem = re.sub(r'[（(【\[].*?[）)】\]]', '', stem)
    stem = re.sub(r'[\s\-_·．.、，,]', '', stem)
    return stem.lower()


by_dir = {}
for t in targets:
    by_dir.setdefault(os.path.dirname((t['path'] or '').lower()), []).append(t)

dir_files = {}
answered_files_in_lib = 0      # 答案文件已在库且有答案
answer_files_not_in_lib = 0    # 答案文件存在但没入库
answer_files_in_lib_noans = 0  # 答案文件在库但 0 答案
no_answer_file = 0
detail = []

for d, ts in by_dir.items():
    if not os.path.isdir(d):
        no_answer_file += len(ts)
        continue
    try:
        files = os.listdir(d)
    except Exception:
        no_answer_file += len(ts)
        continue
    dirk = {}
    for f in files:
        dirk.setdefault(key_of(f), []).append(f)
    for t in ts:
        k = key_of(t['name'])
        cands = [f for f in dirk.get(k, []) if ANSWER_HINT.search(f) and f.lower() != os.path.basename(t['path']).lower()]
        if not cands:
            no_answer_file += 1
            continue
        hit = None
        for f in cands:
            p = os.path.join(d, f).lower()
            r = lib.get(p)
            if r:
                hit = ('lib', r)
                break
        if hit is None:
            answer_files_not_in_lib += 1
            detail.append((t['id'], t['subject'], t['grade'], t['name'][:40], cands[0][:60], 'NOT_IN_LIB'))
        else:
            r = hit[1]
            if (r['answer_count'] or 0) > 0:
                answered_files_in_lib += 1
            else:
                answer_files_in_lib_noans += 1
                detail.append((t['id'], t['subject'], t['grade'], t['name'][:40], cands[0][:60], 'IN_LIB_NOANS'))

print('同目录有答案文件：')
print('  答案文件已在库且有答案 %d' % answered_files_in_lib)
print('  答案文件在库但 0 答案  %d' % answer_files_in_lib_noans)
print('  答案文件存在但未入库  %d' % answer_files_not_in_lib)
print('同目录找不到答案文件     %d' % no_answer_file)

import csv
out = os.path.join(ROOT, 'data', 'export', '答案文件待补_清单.csv')
with open(out, 'w', newline='', encoding='utf-8-sig') as f:
    w = csv.writer(f)
    w.writerow(['目标卷id', '学科', '年级', '目标卷名', '答案文件名', '状态'])
    for row in detail:
        w.writerow(row)
print('明细 %d 行 -> %s' % (len(detail), out))
c.close()

# -*- coding: utf-8 -*-
"""挑 R06 样本：按卷去重取前 8 条，打印题干全貌与图路径"""
import csv, os, sys, sqlite3
sys.stdout.reconfigure(encoding='utf-8')
ROOT = r'E:\jin\netclass'
rows = list(csv.DictReader(open(os.path.join(ROOT, 'data', 'export', 'R06_分型_20261211.csv'), encoding='utf-8-sig')))
c = sqlite3.connect(os.path.join(ROOT, 'data', 'app.db')); c.row_factory = sqlite3.Row
seen = set(); pick = []
for r in rows:
    if r['卷id'] in seen:
        continue
    seen.add(r['卷id']); pick.append(r)
    if len(pick) >= 8:
        break
for r in pick:
    q = c.execute('SELECT id,seq,qtype,stem,answer,options,has_answer,pickable FROM questions WHERE id=?', (int(r['题id']),)).fetchone()
    if not q:
        print(r['题id'], '题已不在库'); continue
    fp = os.path.join(ROOT, 'data', 'media', r['卷id'], r['图名'])
    print('=' * 90)
    print('#%s 卷%s %s %s  图=%s 存在=%s %.1fKB' % (
        q['id'], r['卷id'], (r['卷名'] or '')[:24], r['学科'],
        r['图名'], os.path.exists(fp), (os.path.getsize(fp) / 1024 if os.path.exists(fp) else 0)))
    print(' qtype=%s seq=%s answer=%s has_answer=%s pickable=%s' % (q['qtype'], q['seq'], q['answer'], q['has_answer'], q['pickable']))
    print(' stem: %s' % (q['stem'] or '')[:300])
    print(' opts: %s' % (q['options'] or '')[:120])
    print(' OCR : %s' % r['OCR'])
    print(' 红块=%s 黑块=%s 位置=%s' % (r['红块数'], r['黑块数'], r['红字最低位置']))

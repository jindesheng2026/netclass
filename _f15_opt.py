# -*- coding: utf-8 -*-
"""D439b 选项/解析同类装饰行测量"""
import json
import sqlite3
import importlib.util

spec = importlib.util.spec_from_file_location('m', r'E:\jin\netclass\_f12_strip7.py')
m = importlib.util.module_from_spec(spec)
spec.loader.exec_module(m)

con = sqlite3.connect(r"E:\jin\netclass\data\app.db", timeout=900)
con.row_factory = sqlite3.Row
cur = con.cursor()
cur.execute('PRAGMA busy_timeout=900000')

def opts_of(s):
    if not s:
        return []
    try:
        v = json.loads(s)
        return v if isinstance(v, list) else []
    except Exception:
        return []

bad_o, bad_a = [], []
for r in cur.execute("select id,options,analysis from questions where options like '%（学生版）%'"
                     " or options like '%（解析版）%' or options like '%👉%'"
                     " or analysis like '%（学生版）%' or analysis like '%（解析版）%' or analysis like '%👉%'"):
    if r['options'] and any(k in r['options'] for k in (u'（学生版）', u'（解析版）', u'👉')):
        ops = opts_of(r['options'])
        if ops:
            new = []
            hit = False
            for o in ops:
                if isinstance(o, str) and any(k in o for k in (u'（学生版）', u'（解析版）', u'👉')):
                    n2, notes, ch = m.strip_decoration(o)
                    if ch and n2.strip() and len(n2.strip()) >= 2:
                        new.append(n2)
                        hit = True
                        continue
                new.append(o)
            if hit and new != ops:
                bad_o.append((r['id'], ops, new))
    if r['analysis'] and any(k in r['analysis'] for k in (u'（学生版）', u'（解析版）', u'👉')):
        n2, notes, ch = m.strip_decoration(r['analysis'])
        if ch and len(n2.strip()) >= 12:
            bad_a.append((r['id'], r['analysis'], n2, notes))

print('选项可改 %d 条，样例 %d' % (len(bad_o), min(5, len(bad_o))))
for qid, o, n in bad_o[:5]:
    print('--- #%s\n 旧: %s\n 新: %s' % (qid, json.dumps(o, ensure_ascii=False)[:200], json.dumps(n, ensure_ascii=False)[:200]))
print('\n解析可改 %d 条' % len(bad_a))
for qid, o, n, notes in bad_a[:6]:
    print('--- #%s %s\n 旧: %s\n 新: %s' % (qid, notes, o[-110:].replace('\n', '⏎'), n[-110:].replace('\n', '⏎')))
con.close()

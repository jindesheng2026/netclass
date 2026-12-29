# -*- coding: utf-8 -*-
r"""再补一轮 kp 与解析（P0-2）——只填空值、不覆盖、可回滚。

三条来源，互不冲突：
  A. 解析搬运：同指纹且答案一致的组里，把最长解析搬给缺解析的题
     （复用 tools/complete_analysis.py 的口径，含 IMG 的解析不跨卷搬）
  B. 同指纹搬运 kp / points：同样要求答案一致，只填空
  C. 扩展规则兜底：对 kp 与 points 皆空的在池题，用 tools/kp_rules_ext.py
     的独立规则挂一个知识点，同时写 kp 和 points（points 是 /topics 的数据源）

写库前逐题备份到 _review_bak、记 q_review_log；不碰 questions 其它字段。

用法：
  python tools\enrich_content.py            干跑：统计 + 抽样
  python tools\enrich_content.py --apply    写库（可重复跑）
"""
import argparse
import json
import os
import sqlite3
import sys
import time
from collections import Counter

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, 'tools'))
DB = os.path.join(ROOT, 'data', 'app.db')

from kp_rules_ext import kp_of_ext
from complete_analysis import build as build_analysis

CODE = 'CONTENT_ENRICH'
NOW = time.strftime('%Y-%m-%d %H:%M:%S')


def empty(s):
    return (s or '').strip() in ('', '[]')


def build_kp_carry(c):
    """同指纹 + 答案一致组内搬运 kp/points。返回 [(qid, rid, 'kp'|'points', 值, donor_qid)]"""
    rows = c.execute("""SELECT f.fp, q.id, q.resource_id, q.answer, q.kp, q.points
                        FROM question_fp f JOIN questions q ON q.id=f.qid
                        WHERE q.has_answer=1 AND q.pickable=1""").fetchall()
    groups = {}
    for fp, qid, rid, ans, kp, pts in rows:
        groups.setdefault(fp, []).append((qid, rid, (ans or '').strip(), kp or '', pts or ''))
    out = []
    for fp, items in groups.items():
        pool = {}
        for qid, rid, a, kp, pts in items:
            d = pool.setdefault(a, {'kp': ('', None), 'points': ('', None)})
            if not empty(kp) and len(kp) > len(d['kp'][0]):
                d['kp'] = (kp, qid)
            if not empty(pts) and len(pts) > len(d['points'][0]):
                d['points'] = (pts, qid)
        for qid, rid, a, kp, pts in items:
            d = pool.get(a)
            if not d:
                continue
            for field, cur in (('kp', kp), ('points', pts)):
                val, donor = d[field]
                if empty(cur) and val and donor != qid:
                    out.append((qid, rid, field, val, donor))
    return out


def build_rule(c):
    """对 kp 与 points 皆空的在池题，用扩展规则挂知识点。返回 [(qid, rid, kp, points_json)]"""
    rows = c.execute("""SELECT q.id, q.resource_id, q.stem FROM questions q
                        WHERE q.has_answer=1 AND q.pickable=1
                          AND COALESCE(q.kp,'') IN ('','[]')
                          AND COALESCE(q.points,'') IN ('','[]')""").fetchall()
    out = []
    for qid, rid, stem in rows:
        k = kp_of_ext(stem)
        if k:
            out.append((qid, rid, k, json.dumps([k], ensure_ascii=False)))
    return out


def apply(c, plans):
    """plans: {field: {qid: (rid, value, note)}}；按字段批量更新。"""
    c.execute("""CREATE TABLE IF NOT EXISTS _review_bak(
        id INTEGER PRIMARY KEY AUTOINCREMENT, qid INTEGER, rid INTEGER, code TEXT,
        old_fields TEXT, new_fields TEXT, note TEXT, uid INTEGER, at TEXT)""")
    c.execute("""CREATE TABLE IF NOT EXISTS q_review_log(
        id INTEGER PRIMARY KEY AUTOINCREMENT, qid INTEGER, rid INTEGER, code TEXT,
        action TEXT, detail TEXT, uid INTEGER, at TEXT)""")
    col_of = {'analysis': 'analysis', 'kp': 'kp', 'points': 'points'}
    bak, logs, upd = [], [], {}
    allq = set()
    for field, d in plans.items():
        for qid in d:
            allq.add(qid)
    if allq:
        old = {}
        ids = list(allq)
        for i in range(0, len(ids), 800):               # 避开 SQLite 变量上限
            part = ids[i:i + 800]
            ph = ','.join('?' * len(part))
            for r in c.execute('SELECT id,analysis,kp,points FROM questions WHERE id IN (%s)' % ph,
                               tuple(part)):
                old[r[0]] = {'analysis': r[1], 'kp': r[2], 'points': r[3]}
    else:
        old = {}
    for field, d in plans.items():
        col = col_of[field]
        for qid, (rid, val, note) in d.items():
            o = old.get(qid, {})
            bak.append((qid, rid, CODE,
                        json.dumps({col: o.get(col)}, ensure_ascii=False),
                        json.dumps({col: val}, ensure_ascii=False), note, 0, NOW))
            logs.append((qid, rid, CODE, 'enrich_' + field,
                         json.dumps({'note': note, 'value': val[:80]}, ensure_ascii=False), 0, NOW))
            upd.setdefault(field, []).append((val, qid))
    with c:
        c.executemany('INSERT INTO _review_bak(qid,rid,code,old_fields,new_fields,note,uid,at) '
                      'VALUES(?,?,?,?,?,?,?,?)', bak)
        for field, rows_ in upd.items():
            guard = ("(analysis IS NULL OR TRIM(analysis)='')" if field == 'analysis'
                     else "COALESCE(%s,'') IN ('','[]')" % col_of[field])
            c.executemany('UPDATE questions SET %s=? WHERE id=? AND %s'
                          % (col_of[field], guard), rows_)
        c.executemany('INSERT INTO q_review_log(qid,rid,code,action,detail,uid,at) '
                      'VALUES(?,?,?,?,?,?,?)', logs)
    return len(bak)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--apply', action='store_true')
    a = ap.parse_args()
    c = sqlite3.connect(DB, timeout=180)
    c.execute('PRAGMA busy_timeout=180000')
    t0 = time.time()
    ana = build_analysis(c)
    carry = build_kp_carry(c)
    rule = build_rule(c)
    print('候选：解析搬运 %d，同指纹 kp/points 搬运 %d，扩展规则补知识点 %d（%.1fs）'
          % (len(ana), len(carry), len(rule), time.time() - t0))
    print('规则命中知识点：', Counter(r[2] for r in rule).most_common(12))

    plans = {'analysis': {}, 'kp': {}, 'points': {}}
    for qid, rid, donor, val in ana:
        plans['analysis'][qid] = (rid, val, '同指纹 #%d 搬运解析' % donor)
    for qid, rid, field, val, donor in carry:
        plans[field][qid] = (rid, val, '同指纹 #%d 搬运 %s' % (donor, field))
    for qid, rid, k, pts in rule:
        if qid not in plans['kp']:
            plans['kp'][qid] = (rid, k, '扩展规则补知识点')
        if qid not in plans['points']:
            plans['points'][qid] = (rid, pts, '扩展规则补知识点')
    print('去重后实际写入：解析 %d / kp %d / points %d，合计 %d 题次'
          % (len(plans['analysis']), len(plans['kp']), len(plans['points']),
             sum(len(v) for v in plans.values())))
    for field in ('analysis', 'kp', 'points'):
        for qid, (rid, val, note) in list(plans[field].items())[:3]:
            print('  %s #%d <- %s  %s' % (field, qid, note, str(val)[:70]))
    if not a.apply:
        print('预览模式（--apply 才写）')
        c.close()
        return
    n = apply(c, plans)
    print('已写入 %d 条备份 + 日志，更新 %d 题次' % (n, sum(len(v) for v in plans.values())))
    c.close()


if __name__ == '__main__':
    main()

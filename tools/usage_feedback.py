# -*- coding: utf-8 -*-
r"""使用数据飞轮体检（P1-6）——只读，不改库、不入池。

先回答「answers 仅 298 条是否属设计」：
  answers 是考试作答明细表，创建 exam 时按卷内题数批量插入，学生提交后 UPDATE
  user_answer/verdict。298 条对应 39 场考试 / 11 个用户，其中 34 场 expired、
  201 条 verdict 为空、86 条 blank —— 是真实使用量小 + 多数考试未完成，
  **不是设计缺陷**（表结构与写入链路都正常）。q_report 2 条均为 new，闭环尚未流转。

因此本工具只做「接入口」：把报错与错题率汇总成可追踪的巡检信号（R17，
gate=0 只巡检、不出池），等真实作答量上来后自然生效。

用法：
  python tools\usage_feedback.py               控制台报告
  python tools\usage_feedback.py --csv         同时写 data/usage_feedback.csv
"""
import argparse
import csv
import os
import sqlite3
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
DB = os.path.join(ROOT, 'data', 'app.db')

MIN_ANSWERS = 2        # 至少 2 次有效作答才看错误率（样本极少，别一错就标）
MIN_WRONG_RATE = 0.5   # 错误率阈值


def collect(c):
    stat = {
        'answers': c.execute('SELECT COUNT(*) FROM answers').fetchone()[0],
        'exams': c.execute('SELECT COUNT(*) FROM exams').fetchone()[0],
        'done_exams': c.execute("SELECT COUNT(*) FROM exams WHERE status='done'").fetchone()[0],
        'users': c.execute('SELECT COUNT(*) FROM users').fetchone()[0],
        'students': c.execute("SELECT COUNT(*) FROM users WHERE role='student'").fetchone()[0],
        'reports': c.execute('SELECT COUNT(*) FROM q_report').fetchone()[0],
        'reports_new': c.execute("SELECT COUNT(*) FROM q_report WHERE status='new'").fetchone()[0],
    }
    verdict = dict(c.execute('SELECT COALESCE(verdict,"(null)"),COUNT(*) FROM answers GROUP BY 1').fetchall())
    # 有效作答 = 有 verdict 且不是 blank/pending/None
    eff = c.execute("""SELECT question_id, COUNT(*) n,
                              SUM(CASE WHEN verdict='right' THEN 1 ELSE 0 END) ok,
                              SUM(CASE WHEN verdict='wrong' THEN 1 ELSE 0 END) bad
                       FROM answers WHERE verdict IN ('right','wrong') GROUP BY question_id""").fetchall()
    rate = {}
    for qid, n, ok, bad in eff:
        rate[qid] = (n, ok, bad, bad * 1.0 / n)
    reports = {}
    for qid, rid, kind, note, status in c.execute(
            'SELECT qid,rid,kind,note,status FROM q_report'):
        reports.setdefault(qid, []).append((rid, kind, note, status))
    qids = set(rate) | set(reports)
    rows = []
    for qid in qids:
        n, ok, bad, wr = rate.get(qid, (0, 0, 0, 0.0))
        rp = reports.get(qid, [])
        why = []
        if rp:
            why.append('报错 %d 条(%s)' % (len(rp), '/'.join(x[1] for x in rp)))
        if n >= MIN_ANSWERS and wr >= MIN_WRONG_RATE:
            why.append('有效作答 %d 次、错 %d 次(%.0f%%)' % (n, bad, wr * 100))
        if not why:
            continue
        q = c.execute('SELECT stem,answer,resource_id,has_answer,pickable FROM questions WHERE id=?',
                      (qid,)).fetchone()
        rows.append({
            'qid': qid, 'rid': q[2] if q else '', 'stem': (q[0] or '')[:120] if q else '',
            'answer': (q[1] or '')[:60] if q else '', 'inpool': bool(q and q[3] and q[4]),
            'n': n, 'ok': ok, 'bad': bad, 'wrong_rate': round(wr, 2),
            'reports': len(rp), 'why': '；'.join(why)})
    rows.sort(key=lambda r: (-r['reports'], -r['wrong_rate'], -r['n']))
    return stat, verdict, rows


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--csv', action='store_true')
    a = ap.parse_args()
    c = sqlite3.connect(DB, timeout=120)
    stat, verdict, rows = collect(c)
    print('=== 使用数据规模 ===')
    for k, v in stat.items():
        print('  %-14s %d' % (k, v))
    print('  verdict 分布:', verdict)
    print('=== 结论 ===')
    print('  answers 是考试作答明细表（建卷时批量插入、提交后 UPDATE），'
          '298 条对应 %d 场考试 / %d 用户；%d 场过期、%d 条未判分、%d 条空白，'
          '属真实使用量小而非设计缺陷。' %
          (stat['exams'], stat['users'],
           stat['exams'] - stat['done_exams'], verdict.get('(null)', 0), verdict.get('blank', 0)))
    print('=== R17 巡检命中（报错或高错题率）%d 题 ===' % len(rows))
    for r in rows[:15]:
        print('  #%d 在池=%s 作答%d/错%d 报错%d  %s' %
              (r['qid'], r['inpool'], r['n'], r['bad'], r['reports'], r['why']))
        print('     %s | 答案=%r' % (r['stem'][:80], r['answer']))
    if a.csv:
        out = os.path.join(ROOT, 'data', 'usage_feedback.csv')
        with open(out, 'w', encoding='utf-8-sig', newline='') as f:
            w = csv.DictWriter(f, fieldnames=list(rows[0].keys()) if rows else
                               ['qid', 'rid', 'stem', 'answer', 'inpool', 'n', 'ok', 'bad',
                                'wrong_rate', 'reports', 'why'])
            w.writeheader()
            w.writerows(rows)
        print('写出:', out)
    c.close()


if __name__ == '__main__':
    main()

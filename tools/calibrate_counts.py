# -*- coding: utf-8 -*-
"""校准 resources.question_count / answer_count / parse_status

背景：answer_count 是入库时快照，后续重解析/清洗后没回填，导致
  - 968 张卷显示"不可开考"，实际 ≥3 题可判分（白白损失）
  - 93 张卷显示"可开考"，点进去题不够

用法：python tools/calibrate_counts.py [--apply]
不带 --apply 只统计不改库。
"""
import csv
import os
import sqlite3
import sys
import time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DB = os.path.join(ROOT, 'data', 'app.db')
OUT = os.path.join(ROOT, 'data', 'export')

SQL = """
SELECT r.id, r.name, COALESCE(r.question_count,0) qc, COALESCE(r.answer_count,0) ac,
       COALESCE(r.parse_status,'') ps,
       COALESCE(t.qn,0) real_q, COALESCE(t.an,0) real_a
FROM resources r
LEFT JOIN (SELECT resource_id,
                  COUNT(*) qn,
                  SUM(CASE WHEN has_answer=1 AND COALESCE(opts_bad,0)=0 THEN 1 ELSE 0 END) an
           FROM questions GROUP BY resource_id) t ON t.resource_id = r.id
WHERE r.dup_of IS NULL
"""


def main():
    apply = '--apply' in sys.argv
    c = sqlite3.connect(DB)
    c.row_factory = sqlite3.Row
    rows = c.execute(SQL).fetchall()

    qc_chg = ac_chg = ps_chg = 0
    gate_gain = gate_loss = 0
    upd = []
    for r in rows:
        new_q, new_a, new_ps = r['real_q'], r['real_a'], r['ps']
        if new_a >= 3 and new_ps in ('noanswer', 'failed', 'pending'):
            new_ps = 'parsed'
            ps_chg += 1
        elif new_a == 0 and new_q > 0 and new_ps == 'parsed':
            new_ps = 'noanswer'
            ps_chg += 1
        if new_q != r['qc']:
            qc_chg += 1
        if new_a != r['ac']:
            ac_chg += 1
        if r['ac'] < 3 <= new_a:
            gate_gain += 1
        if new_a < 3 <= r['ac']:
            gate_loss += 1
        if new_q != r['qc'] or new_a != r['ac'] or new_ps != r['ps']:
            upd.append((new_q, new_a, new_ps, r['id'], r['qc'], r['ac'], r['ps'], r['name']))

    print('去重卷总数        %d' % len(rows))
    print('题数需改          %d' % qc_chg)
    print('可判分题数需改    %d' % ac_chg)
    print('状态需改          %d' % ps_chg)
    print('从"不可开考"变为"可开考" %d 张' % gate_gain)
    print('从"可开考"变为"不可开考" %d 张（虚高，点进去会扑空）' % gate_loss)

    os.makedirs(OUT, exist_ok=True)
    stamp = time.strftime('%Y%m%d%H%M%S')
    with open(os.path.join(OUT, 'answer_count_校准_%s.csv' % stamp), 'w', newline='', encoding='utf-8-sig') as f:
        w = csv.writer(f)
        w.writerow(['资源ID', '名称', '原题数', '新题数', '原可判分', '新可判分', '原状态', '新状态'])
        for u in upd:
            w.writerow([u[3], u[7][:80] if u[7] else '', u[4], u[0], u[5], u[1], u[6], u[2]])
    print('变更明细已留档 data/export/answer_count_校准_%s.csv（%d 条）' % (stamp, len(upd)))

    if not apply:
        print('\n（预览模式，未改库；加 --apply 执行）')
        return 0

    for u in upd:
        c.execute('UPDATE resources SET question_count=?, answer_count=?, parse_status=? WHERE id=?',
                  (u[0], u[1], u[2], u[3]))
    c.commit()
    left = c.execute("SELECT COUNT(*) FROM resources WHERE dup_of IS NULL").fetchone()[0]
    c.close()
    print('\n已写入 %d 条（库内去重卷 %d）' % (len(upd), left))
    return 0


if __name__ == '__main__':
    sys.exit(main())

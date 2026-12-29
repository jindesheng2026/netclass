# -*- coding: utf-8 -*-
"""组卷质量巡检：同一份卷里会不会重题、混学科、混进无答案题

用法：python tools/audit_paper_quality.py
"""
import json
import os
import sqlite3
import sys

import requests
from werkzeug.security import generate_password_hash

BASE = 'http://127.0.0.1:8000'
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DB = os.path.join(ROOT, 'data', 'app.db')

ok = fail = 0
U = 'pqtest_t'
PW = 'test123456'
CASES = [('九年级', '数学', ''), ('八年级', '数学', ''), ('九年级', '物理', ''),
         ('九年级', '化学', ''), ('七年级', '语文', ''), ('八年级', '英语', '')]
QUOTA = {'choice': 10, 'fill': 6, 'calc': 2, 'solve': 7}


def chk(name, cond, extra=''):
    global ok, fail
    if cond:
        ok += 1
        print('  [OK] %s %s' % (name, extra))
    else:
        fail += 1
        print('  [!!] %s %s' % (name, extra))


def main():
    c = sqlite3.connect(DB, timeout=30)
    c.row_factory = sqlite3.Row
    dids = []
    try:
        c.execute('DELETE FROM users WHERE username=?', (U,))
        c.execute("INSERT INTO users(username,password_hash,name,role,grade,subjects,created_at,approved)"
                  ' VALUES(?,?,?,?,?,?,?,1)', (U, generate_password_hash(PW), '组卷测试', 'teacher',
                                              '九年级', '数学,物理,化学,语文,英语', '2026-12-03 23:30:00'))
        uid = c.execute('SELECT id FROM users WHERE username=?', (U,)).fetchone()['id']
        c.commit()

        s = requests.Session()
        s.post(BASE + '/login', data={'username': U, 'password': PW},
               headers={'CF-Connecting-IP': '203.0.113.61'}, timeout=20, allow_redirects=False)

        print('== 六种组合各卷一次（25 题）')
        for grade, subject, diff in CASES:
            data = {'grade': grade, 'subject': subject, 'difficulty': diff}
            data.update(QUOTA)
            r = s.post(BASE + '/practice/build', data=data, timeout=60, allow_redirects=False)
            d = c.execute('SELECT * FROM paper_drafts WHERE user_id=? ORDER BY id DESC LIMIT 1',
                          (uid,)).fetchone()
            if not d:
                chk('%s%s 组卷成功' % (grade, subject), False, 'HTTP %d' % r.status_code)
                continue
            dids.append(d['id'])
            ids = json.loads(d['question_ids'])
            print('\n-- %s%s：%d 题' % (grade, subject, len(ids)))
            chk(' 题号不重复', len(ids) == len(set(ids)), '重复 %d 个' % (len(ids) - len(set(ids))))
            if not ids:
                continue
            qs = c.execute('SELECT * FROM questions WHERE id IN (%s)' % ','.join(map(str, ids))).fetchall()
            chk(' 全部查得到', len(qs) == len(ids), '%d/%d' % (len(qs), len(ids)))
            bad_ans = [q['id'] for q in qs if not q['has_answer']]
            chk(' 全是带答案的题', not bad_ans, '无答案 %d 道 %s' % (len(bad_ans), bad_ans[:3]))
            bad_opt = [q['id'] for q in qs if q['opts_bad']]
            chk(' 没有选项坏题', not bad_opt, str(bad_opt[:3]))
            bad_stem = [q['id'] for q in qs if (q['stem'] or '').startswith('（题干缺失') or len(q['stem'] or '') < 8]
            chk(' 没有残缺题干', not bad_stem, str(bad_stem[:3]))
            wrong_subj = []
            for q in qs:
                rj = c.execute('SELECT subject FROM resources WHERE id=?', (q['resource_id'],)).fetchone()
                if rj and rj['subject'] != subject:
                    wrong_subj.append((q['id'], rj['subject']))
            chk(' 学科没串', not wrong_subj, str(wrong_subj[:3]))
            kinds = {}
            for q in qs:
                kinds[q['qtype']] = kinds.get(q['qtype'], 0) + 1
            print('     题型分布 %s' % kinds)

        print('\n== 高难度卷也看一眼（九年级数学·难）')
        data = {'grade': '九年级', 'subject': '数学', 'difficulty': '难'}
        data.update(QUOTA)
        s.post(BASE + '/practice/build', data=data, timeout=60, allow_redirects=False)
        d = c.execute('SELECT * FROM paper_drafts WHERE user_id=? ORDER BY id DESC LIMIT 1', (uid,)).fetchone()
        if d:
            dids.append(d['id'])
            ids = json.loads(d['question_ids'])
            chk('难卷也有题', len(ids) > 0, '%d 题' % len(ids))
            chk('难卷题号不重复', len(ids) == len(set(ids)))
            qs = c.execute('SELECT difficulty FROM questions WHERE id IN (%s)' % ','.join(map(str, ids))).fetchall() if ids else []
            hard = sum(1 for q in qs if q['difficulty'] == '难')
            print('     难档题 %d / %d' % (hard, len(qs)))
    finally:
        for d in dids:
            c.execute('DELETE FROM paper_drafts WHERE id=?', (d,))
        c.execute('DELETE FROM paper_drafts WHERE user_id=?', (uid,))
        c.execute('DELETE FROM login_events WHERE user_id=?', (uid,))
        c.execute('DELETE FROM users WHERE username=?', (U,))
        c.commit()
        c.close()
        print('\n清理完成')

    print('\n结果：%d 通过 / %d 失败' % (ok, fail))
    return 1 if fail else 0


if __name__ == '__main__':
    sys.exit(main())

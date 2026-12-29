# -*- coding: utf-8 -*-
"""老师手填答案的"同题副本自动补答案"是否只补真正同题

场景：题库里同一道题以多个副本存在，老师给一份填答案后，其余副本自动补。
风险：题干相同但选项顺序不同（选择题答案字母会错位）或题型不同，不能一起补。

用法：python tools/test_fill_spread.py [BASE]
"""
import json
import os
import sqlite3
import sys
import time

import requests
from werkzeug.security import generate_password_hash

BASE = (sys.argv[1] if len(sys.argv) > 1 else 'http://127.0.0.1:8000').rstrip('/')
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DB = os.path.join(ROOT, 'data', 'app.db')
TAG = str(int(time.time()))[-5:]
PW = 'test1234'
T = 'sp_t_' + TAG
STEM = '下列各数中，最小的数是（　），请把正确选项的字母填在括号里'
OPTS_A = ['-3', '-1', '0', '2']
OPTS_B = ['0', '-1', '-3', '2']

ok = fail = 0
bad = []


def chk(n, c, e=''):
    global ok, fail
    if c:
        ok += 1
        print('  [OK]   %s %s' % (n, e))
    else:
        fail += 1
        bad.append('%s %s' % (n, e))
        print('  [!!]   %s %s' % (n, e))


def conn():
    c = sqlite3.connect(DB)
    c.row_factory = sqlite3.Row
    return c


def cleanup():
    c = conn()
    rid = c.execute("SELECT id FROM resources WHERE name LIKE '__TEST_SPREAD%'").fetchone()
    if rid:
        c.execute('DELETE FROM questions WHERE resource_id=?', (rid['id'],))
        c.execute('DELETE FROM resources WHERE id=?', (rid['id'],))
    c.execute("DELETE FROM users WHERE username GLOB 'sp_t_*'")
    c.commit()
    left = c.execute("SELECT COUNT(*) c FROM resources WHERE name LIKE '__TEST_SPREAD%'").fetchone()['c']
    c.close()
    print('  清理完成，残留资源 %d' % left)


def main():
    cleanup()
    c = conn()
    c.execute("""INSERT INTO users(username,password_hash,name,role,subjects,approved,created_at)
                 VALUES(?,?,?,?,?,1,datetime('now','localtime'))""",
              (T, generate_password_hash(PW), '补答老师', 'teacher', '数学'))
    rid = c.execute("""INSERT INTO resources(path,name,ext,stage,grade,subject,category,dup_of,
                        parse_status,question_count,answer_count,quality)
                       VALUES(?,?,?,?,?,?,?,NULL,?,?,?,?)""",
                    ('__test__/spread.doc', '__TEST_SPREAD_%s.doc' % TAG, 'doc', '初中', '七年级', '数学',
                     '同步练', 'parsed', 4, 0, 50)).lastrowid

    def add(seq, qtype, opts, ans, has):
        return c.execute("""INSERT INTO questions(resource_id,seq,qtype,stem,options,answer,analysis,
                             has_answer,points,score,difficulty)
                             VALUES(?,?,?,?,?,?,?,?,?,?,?)""",
                         (rid, seq, qtype, STEM, json.dumps(opts, ensure_ascii=False) if opts else None,
                          ans, '', has, '', 3, '')).lastrowid

    q_a = add(1, 'choice', OPTS_A, '', 0)   # 老师要改的这份
    q_same = add(2, 'choice', OPTS_A, '', 0)   # 完全同题 → 应被补
    q_shuf = add(3, 'choice', OPTS_B, '', 0)   # 选项顺序不同 → 不该补
    q_judge = add(4, 'judge', None, '', 0)   # 题型不同 → 不该补
    c.commit()
    c.close()

    t = requests.Session()
    t.post(BASE + '/login', data={'username': T, 'password': PW}, timeout=60)

    print('1) 打开编辑页')
    r = t.get(BASE + '/question/%d/edit' % q_a, timeout=60)
    chk('编辑页 200', r.status_code == 200, str(r.status_code))

    print('\n2) 保存答案「A」并观察副本')
    r = t.post(BASE + '/question/%d/edit' % q_a,
               data={'stem': STEM, 'answer': 'A', 'analysis': '',
                     'optlines': '\n'.join(OPTS_A)}, timeout=60, allow_redirects=True)
    chk('保存成功', r.status_code == 200, str(r.status_code))
    c = conn()
    got = {x['id']: dict(x) for x in c.execute(
        'SELECT id,qtype,answer,has_answer FROM questions WHERE resource_id=?', (rid,))}
    c.close()
    chk('本份已写入答案', got[q_a]['answer'] == 'A' and got[q_a]['has_answer'] == 1,
        '%s/%s' % (got[q_a]['answer'], got[q_a]['has_answer']))
    chk('同题同选项的副本被补上', got[q_same]['answer'] == 'A' and got[q_same]['has_answer'] == 1,
        '%s/%s' % (got[q_same]['answer'], got[q_same]['has_answer']))
    chk('选项顺序不同的副本没被补', got[q_shuf]['has_answer'] == 0 and got[q_shuf]['answer'] == '',
        '%s/%s' % (got[q_shuf]['answer'], got[q_shuf]['has_answer']))
    chk('题型不同的副本没被补', got[q_judge]['has_answer'] == 0 and got[q_judge]['answer'] == '',
        '%s/%s' % (got[q_judge]['answer'], got[q_judge]['has_answer']))

    print('\n3) 题干过短不保存')
    r = t.post(BASE + '/question/%d/edit' % q_a, data={'stem': 'ab', 'answer': 'B'},
               timeout=60, allow_redirects=True)
    c = conn()
    still = c.execute('SELECT answer FROM questions WHERE id=?', (q_a,)).fetchone()['answer']
    c.close()
    chk('题干太短被拒，原答案还在', still == 'A', still)

    print('\n4) 清空答案会退出可判分')
    r = t.post(BASE + '/question/%d/edit' % q_a,
               data={'stem': STEM, 'answer': '', 'analysis': '', 'optlines': '\n'.join(OPTS_A)},
               timeout=60, allow_redirects=True)
    c = conn()
    after = c.execute('SELECT answer, has_answer FROM questions WHERE id=?', (q_a,)).fetchone()
    c.close()
    chk('清空后 has_answer=0', (after['answer'] or '') == '' and after['has_answer'] == 0,
        '%s/%s' % (after['answer'], after['has_answer']))

    cleanup()
    print('\n结果：通过 %d，问题 %d' % (ok, fail))
    for b in bad:
        print('  ·', b)
    return 0 if fail == 0 else 1


if __name__ == '__main__':
    try:
        rc = main()
    finally:
        try:
            cleanup()
        except Exception as e:
            print('  [!!] 清理失败：%s' % e)
    sys.exit(rc)

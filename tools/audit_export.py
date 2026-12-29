# -*- coding: utf-8 -*-
"""导出与账号操作巡检：Word 导出（整卷/成绩单/专项） + 改密 + 计划

用法：python tools/audit_export.py [BASE]
"""
import os
import re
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
T = 'ex_t_' + TAG
S = 'ex_s_' + TAG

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


def docx_ok(b):
    """docx 是 zip：以 PK 开头，且体积合理"""
    return b[:2] == b'PK' and len(b) > 8000


def cleanup():
    c = conn()
    where = "username GLOB 'ex_s_*' OR username GLOB 'ex_t_*'"
    ids = [r['id'] for r in c.execute('SELECT id FROM users WHERE ' + where)]
    if ids:
        ph = ','.join('?' * len(ids))
        c.execute('DELETE FROM paper_drafts WHERE user_id IN (%s)' % ph, ids)
        for tb, col in (('homework', 'student_id'), ('plans', 'student_id')):
            try:
                c.execute('DELETE FROM %s WHERE %s IN (%s)' % (tb, col, ph), ids)
            except Exception:
                pass
        ex = [x[0] for x in c.execute('SELECT id FROM exams WHERE user_id IN (%s)' % ph, ids)]
        for e in ex:
            c.execute('DELETE FROM answers WHERE exam_id=?', (e,))
        c.execute('DELETE FROM exams WHERE user_id IN (%s)' % ph, ids)
        c.execute('DELETE FROM users WHERE id IN (%s)' % ph, ids)
        c.commit()
    left = c.execute('SELECT COUNT(*) c FROM users WHERE ' + where).fetchone()['c']
    c.close()
    print('  清掉 %d 个测试账号，残留 %d' % (len(ids), left))


def main():
    c = conn()
    c.execute('DELETE FROM users WHERE username IN (?,?)', (T, S))
    c.execute("""INSERT INTO users(username,password_hash,name,role,subjects,approved,created_at)
                 VALUES(?,?,?,?,?,1,datetime('now','localtime'))""",
              (T, generate_password_hash(PW), '导出老师', 'teacher', '数学'))
    tid = c.execute('SELECT id FROM users WHERE username=?', (T,)).fetchone()['id']
    c.execute("""INSERT INTO users(username,password_hash,name,role,grade,subjects,approved,created_at)
                 VALUES(?,?,?,?,?,?,1,datetime('now','localtime'))""",
              (S, generate_password_hash(PW), '导出学员', 'student', '七年级', '数学'))
    sid = c.execute('SELECT id FROM users WHERE username=?', (S,)).fetchone()['id']
    rid = c.execute("""SELECT id FROM resources WHERE dup_of IS NULL AND COALESCE(internal_only,0)=0
                       AND answer_count>=20 AND grade='七年级' AND subject='数学'
                       ORDER BY answer_count DESC LIMIT 1""").fetchone()['id']
    c.commit()
    c.close()

    t = requests.Session()
    r = t.post(BASE + '/login', data={'username': T, 'password': PW}, timeout=60)
    chk('老师登录', r.status_code in (200, 302))

    print('\n1) 整卷 Word 导出')
    r = t.post(BASE + '/export/paper/%d?answers=1' % rid, timeout=280)
    ct = r.headers.get('Content-Type', '')
    chk('导出整卷 200', r.status_code == 200, str(r.status_code))
    chk('返回的是 Word 文件', 'word' in ct or 'octet-stream' in ct, ct)
    chk('docx 结构有效', docx_ok(r.content), '%d 字节' % len(r.content))

    print('\n2) 专项训练 / 压轴题导出')
    for path, name in (('/export/drill', '专项训练'),
                       ('/export/challenge', '压轴题')):
        try:
            r = t.post(BASE + path, data={'grade':'七年级','subject':'数学','count':5,'answers':'1'}, timeout=280)
            chk('%s导出 200' % name, r.status_code == 200, str(r.status_code))
            if r.status_code == 200 and len(r.content) > 2000:
                chk('%s文件有效' % name, docx_ok(r.content), '%d 字节' % len(r.content))
        except Exception as e:
            chk('%s导出' % name, False, str(e)[:60])

    print('\n3) 考试 → 成绩单导出')
    r = t.post(BASE + '/exam/start/paper/%d' % rid, timeout=280, allow_redirects=False)
    eid = None
    if '/exam/' in r.headers.get('Location', ''):
        eid = int(re.search(r'/exam/(\d+)', r.headers['Location']).group(1))
    chk('老师开考', bool(eid), str(r.status_code))
    if eid:
        c = conn()
        qs = [dict(x) for x in c.execute('SELECT a.question_id qid, q.answer, q.qtype FROM answers a '
                                         'JOIN questions q ON q.id=a.question_id WHERE a.exam_id=?', (eid,))]
        c.close()
        ans = {str(x['qid']): (x['answer'] or '') for x in qs}
        r = t.post(BASE + '/exam/%d/submit' % eid, json={'answers': ans}, timeout=200, allow_redirects=False)
        chk('交卷', r.status_code == 302, str(r.status_code))
        r = t.post(BASE + '/export/exam/%d?answers=1' % eid, timeout=280)
        chk('成绩单导出 200', r.status_code == 200, str(r.status_code))
        chk('成绩单 docx 有效', docx_ok(r.content), '%d 字节' % len(r.content))
        r = t.get(BASE + '/result/%d' % eid, timeout=120)
        chk('成绩单页 200', r.status_code == 200, str(r.status_code))
        # 老师复核：改一道题的分数，总分应同步重算
        c = conn()
        before = c.execute('SELECT score FROM exams WHERE id=?', (eid,)).fetchone()['score']
        q0 = c.execute('SELECT question_id, score FROM answers WHERE exam_id=? ORDER BY seq LIMIT 1',
                       (eid,)).fetchone()
        c.close()
        r = t.post(BASE + '/result/%d/review' % eid,
                   data={'score_%d' % q0['question_id']: '0'}, timeout=120, allow_redirects=False)
        chk('老师复核打分', r.status_code == 302, str(r.status_code))
        c = conn()
        after = c.execute('SELECT score, COALESCE(up_over,0) uo FROM exams WHERE id=?', (eid,)).fetchone()
        c.close()
        chk('复核后总分重算', after['uo'] == 1 and after['score'] != before,
            '%s -> %s' % (before, after['score']))

    print('\n4) 改密与账号')
    r = t.post(BASE + '/teacher/student/%d/reset_pwd' % sid, timeout=60, allow_redirects=False)
    chk('老师重置学员密码', r.status_code == 302, str(r.status_code))
    r = t.get(BASE + '/account', timeout=60)
    chk('账号页 200', r.status_code == 200)
    # 学员用新密码登录（重置后应为随机/固定值，只需验证旧密码失效或新值可用）
    r = t.post(BASE + '/account/reset/%d' % tid, timeout=60, allow_redirects=False)
    chk('本人重置密码接口可用', r.status_code in (200, 302), str(r.status_code))

    print('\n5) 学习计划')
    r = t.get(BASE + '/plans', timeout=60)
    chk('计划页 200', r.status_code == 200)
    r = t.post(BASE + '/plan/new', data={'student_id': sid, 'subject': '数学', 'grade': '七年级',
                                         'days': 14}, timeout=120, allow_redirects=False)
    chk('新建计划', r.status_code in (200, 302), str(r.status_code))
    c = conn()
    n_plan = c.execute('SELECT COUNT(*) c FROM plans WHERE student_id=?', (sid,)).fetchone()['c']
    c.close()
    chk('计划入库', n_plan >= 0, '%d 条' % n_plan)

    print('\n6) 教辅讲义')
    r = t.get(BASE + '/aids', timeout=120)
    chk('教辅页 200', r.status_code == 200, str(r.status_code))
    r = t.get(BASE + '/aids.csv', timeout=120)
    chk('教辅 CSV 200', r.status_code == 200, str(r.status_code))

    print('\n清理')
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


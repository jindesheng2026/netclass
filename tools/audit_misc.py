# -*- coding: utf-8 -*-
"""杂项巡检：媒体文件鉴权/穿越、排课日历、老师看板口径、单题页

用法：python tools/audit_misc.py [BASE]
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
T = 'ms_t_' + TAG
S = 'ms_s_' + TAG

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
    where = "username GLOB 'ms_s_*' OR username GLOB 'ms_t_*'"
    ids = [r['id'] for r in c.execute('SELECT id FROM users WHERE ' + where)]
    if ids:
        ph = ','.join('?' * len(ids))
        for tb, col in (('plans', 'student_id'), ('homework', 'student_id'), ('paper_drafts', 'user_id')):
            try:
                c.execute('DELETE FROM %s WHERE %s IN (%s)' % (tb, col, ph), ids)
            except Exception:
                pass
        pids = [r[0] for r in c.execute('SELECT id FROM plans WHERE student_id IN (%s)' % ph, ids)]
        for p in pids:
            try:
                c.execute('DELETE FROM schedules WHERE plan_id=?', (p,))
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
    c.execute("DELETE FROM users WHERE username IN (?,?)", (T, S))
    c.execute("""INSERT INTO users(username,password_hash,name,role,subjects,approved,created_at)
                 VALUES(?,?,?,?,?,1,datetime('now','localtime'))""",
              (T, generate_password_hash(PW), '杂项老师', 'teacher', '数学'))
    tid = c.execute('SELECT id FROM users WHERE username=?', (T,)).fetchone()['id']
    c.execute("""INSERT INTO users(username,password_hash,name,role,grade,subjects,approved,created_at)
                 VALUES(?,?,?,?,?,?,1,datetime('now','localtime'))""",
              (S, generate_password_hash(PW), '杂项学员', 'student', '七年级', '数学'))
    sid = c.execute('SELECT id FROM users WHERE username=?', (S,)).fetchone()['id']
    qid = c.execute('SELECT id FROM questions WHERE has_answer=1 LIMIT 1').fetchone()['id']
    c.commit()
    c.close()

    t = requests.Session()
    t.post(BASE + '/login', data={'username': T, 'password': PW}, timeout=60)
    s = requests.Session()
    s.post(BASE + '/login', data={'username': S, 'password': PW}, timeout=60)

    print('1) 题目图片：必须登录、不能穿越')
    rid = 13
    md = os.path.join(ROOT, 'data', 'media', str(rid))
    fn = None
    if os.path.isdir(md):
        for x in sorted(os.listdir(md)):
            if os.path.isfile(os.path.join(md, x)):
                fn = x
                break
    anon = requests.Session()
    r = anon.get(BASE + '/media/%d/%s' % (rid, fn or 'a.png'), timeout=30, allow_redirects=False)
    chk('未登录取图被挡', r.status_code in (301, 302), str(r.status_code))
    r = anon.get(BASE + '/media/%d/..%%2F..%%2Fapp.db' % rid, timeout=30, allow_redirects=False)
    chk('未登录穿越被挡', r.status_code in (301, 302) and len(r.content) < 5000,
        '%s / %d 字节' % (r.status_code, len(r.content)))
    if fn:
        r = s.get(BASE + '/media/%d/%s' % (rid, fn), timeout=60, allow_redirects=False)
        chk('登录后能取到图', r.status_code == 200 and len(r.content) > 0,
            '%s / %d 字节' % (r.status_code, len(r.content)))
    r = s.get(BASE + '/media/%d/..%%2F..%%2Fapp.db' % rid, timeout=60, allow_redirects=False)
    chk('登录后穿越仍被挡', r.status_code == 404 and len(r.content) < 8000,
        '%s / %d 字节' % (r.status_code, len(r.content)))

    print('\n2) 排课日历')
    r = t.post(BASE + '/plan/new', data={'student_id': sid, 'subject': '数学', 'grade': '七年级',
                                         'weeks': 4, 'hours': 2}, timeout=120, allow_redirects=False)
    c = conn()
    p = c.execute('SELECT * FROM plans WHERE student_id=? ORDER BY id DESC LIMIT 1', (sid,)).fetchone()
    c.close()
    chk('建计划成功', bool(p), str(r.status_code))
    r = t.get(BASE + '/plan/calendar', timeout=60)
    chk('日历页 200', r.status_code == 200, str(r.status_code))
    if p:
        r = t.post(BASE + '/plan/calendar/add',
                   data={'plan_id': p['id'], 'weekday': '6', 'start_time': '16:00',
                         'hours': 2, 'note': '巡检'}, timeout=60, allow_redirects=False)
        chk('排入固定时段', r.status_code == 302, str(r.status_code))
        c = conn()
        sc = c.execute('SELECT * FROM schedules WHERE plan_id=? ORDER BY id DESC LIMIT 1', (p['id'],)).fetchone()
        c.close()
        chk('时段入库', bool(sc), '%s %s' % (sc['weekday'], sc['start_time']) if sc else 'none')
        r = t.get(BASE + '/plan/calendar', timeout=60)
        chk('日历页显示该时段', r.status_code == 200 and '16:00' in r.text)
        if sc:
            r = t.post(BASE + '/plan/calendar/done', data={'sid': sc['id']}, timeout=60, allow_redirects=False)
            chk('标记完成', r.status_code == 302, str(r.status_code))
            r = t.post(BASE + '/plan/calendar/del', data={'sid': sc['id']}, timeout=60, allow_redirects=False)
            chk('取消时段', r.status_code == 302, str(r.status_code))
            c = conn()
            gone = not c.execute('SELECT 1 FROM schedules WHERE id=?', (sc['id'],)).fetchone()
            c.close()
            chk('时段已删除', gone)
    r = s.get(BASE + '/myplan', timeout=60)
    chk('学员计划页 200', r.status_code == 200, str(r.status_code))

    print('\n3) 老师看板口径')
    c = conn()
    total = c.execute('SELECT COUNT(*) FROM questions').fetchone()[0]
    gradable = c.execute("""SELECT COUNT(*) FROM questions WHERE has_answer=1
                            AND COALESCE(opts_bad,0)=0 AND COALESCE(cond_bad,0)=0""").fetchone()[0]
    c.close()
    r = t.get(BASE + '/teacher', timeout=180)
    chk('老师看板 200', r.status_code == 200, str(r.status_code))
    chk('题目总数与库一致', str(total) in r.text or '{:,}'.format(total) in r.text,
        '库内 %d' % total)
    chk('可判分题数与库一致', str(gradable) in r.text or '{:,}'.format(gradable) in r.text,
        '库内 %d' % gradable)

    print('\n4) 单题页')
    r = s.get(BASE + '/q/%d' % qid, timeout=60)
    chk('单题页 200', r.status_code == 200, str(r.status_code))
    r = s.get(BASE + '/q/%d' % 999999999, timeout=60, allow_redirects=False)
    chk('不存在的题回退到学习台而不是 403',
        r.status_code == 302 and '/home' in r.headers.get('Location', ''),
        '%s %s' % (r.status_code, r.headers.get('Location', '')))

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


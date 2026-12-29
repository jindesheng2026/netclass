# -*- coding: utf-8 -*-
"""运营链路巡检：作业布置→学员做→交卷结算 / 多人并发表压

用法：python tools/audit_ops.py [BASE]
"""
import json
import os
import re
import sqlite3
import sys
import threading
import time

import requests
from werkzeug.security import generate_password_hash

BASE = (sys.argv[1] if len(sys.argv) > 1 else 'http://127.0.0.1:8000').rstrip('/')
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DB = os.path.join(ROOT, 'data', 'app.db')
TAG = str(int(time.time()))[-5:]
PW = 'test1234'
T = 'op_t_' + TAG
SN = 'op_s_%s_%d' % (TAG, i) if False else None
STUDENTS = ['op_s_%s_%d' % (TAG, i) for i in range(8)]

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


def right_answer(row):
    a = (row['answer'] or '').strip()
    if row['qtype'] == 'judge':
        return '对' if a in ('对', '正确', '√', '是', 'T', 'true', 'True', '1') else '错'
    return a


def main():
    c = conn()
    c.execute("DELETE FROM users WHERE username=? OR username GLOB 'op_s_%s_*'" % TAG, (T,))
    c.execute("""INSERT INTO users(username,password_hash,name,role,subjects,created_at,approved)
                 VALUES(?,?,?,?,?,datetime('now','localtime'),1)""",
              (T, generate_password_hash(PW), '运营老师', 'teacher', '数学'))
    t_uid = c.execute('SELECT id FROM users WHERE username=?', (T,)).fetchone()['id']
    sids = {}
    for un in STUDENTS:
        c.execute("""INSERT INTO users(username,password_hash,name,role,grade,subjects,created_at,approved)
                     VALUES(?,?,?,?,?,?,datetime('now','localtime'),1)""",
                  (un, generate_password_hash(PW), un, 'student', '七年级', '数学'))
        sids[un] = c.execute('SELECT id FROM users WHERE username=?', (un,)).fetchone()['id']
    c.commit()
    c.close()

    t = requests.Session()
    t.post(BASE + '/login', data={'username': T, 'password': PW}, timeout=60)
    s0 = requests.Session()
    s0.post(BASE + '/login', data={'username': STUDENTS[0], 'password': PW}, timeout=60)

    print('1) 老师布置作业')
    r = t.post(BASE + '/homework/new', data={'student_id': sids[STUDENTS[0]], 'grade': '七年级',
                                             'subject': '数学', 'topic': '', 'qcount': 5,
                                             'difficulty': '', 'due_date': '', 'note': '巡检'},
               timeout=120, allow_redirects=False)
    chk('布置成功', r.status_code == 302, str(r.status_code))
    c = conn()
    h = c.execute('SELECT * FROM homework WHERE student_id=? ORDER BY id DESC LIMIT 1',
                  (sids[STUDENTS[0]],)).fetchone()
    c.close()
    chk('作业入库待做', bool(h) and h['status'] == 'todo', h['status'] if h else 'none')
    hid = h['id'] if h else None

    print('\n2) 学员开始做并交卷')
    if hid:
        r = s0.post(BASE + '/homework/%d/start' % hid, timeout=280, allow_redirects=False)
        loc = r.headers.get('Location', '')
        chk('开始作业进入考试', r.status_code == 302 and '/exam/' in loc, loc)
        eid = int(re.search(r'/exam/(\d+)', loc).group(1)) if '/exam/' in loc else None
        if eid:
            c = conn()
            rows = c.execute('SELECT a.question_id qid, q.qtype, q.answer FROM answers a '
                             'JOIN questions q ON q.id=a.question_id WHERE a.exam_id=?', (eid,)).fetchall()
            c.close()
            ans = {str(x['qid']): right_answer(x) for x in rows}
            r = s0.post(BASE + '/exam/%d/submit' % eid, json={'answers': ans}, timeout=200,
                        allow_redirects=False)
            chk('作业交卷成功', r.status_code == 302, str(r.status_code))
            c = conn()
            h2 = c.execute('SELECT * FROM homework WHERE id=?', (hid,)).fetchone()
            e2 = c.execute('SELECT status,score,total_score FROM exams WHERE id=?', (eid,)).fetchone()
            c.close()
            chk('作业状态转 done', h2['status'] == 'done', h2['status'])
            chk('作业分数已回写', h2['score'] is not None, str(h2['score']))
            chk('作业分数与考试一致', e2 and abs((h2['score'] or 0) - (e2['score'] or 0)) < 1e-6,
                '%s vs %s' % (h2['score'], e2['score'] if e2 else '?'))
            r = s0.post(BASE + '/homework/%d/start' % hid, timeout=60, allow_redirects=False)
            chk('已交作业不能再做', r.status_code == 302 and '/exam/' not in r.headers.get('Location', ''),
                r.headers.get('Location', ''))
        r = s0.post(BASE + '/homework/%d/del' % hid, timeout=60, allow_redirects=False)
        chk('学员删不了作业', r.status_code == 403, str(r.status_code))
        r = t.post(BASE + '/homework/%d/del' % hid, timeout=60, allow_redirects=False)
        chk('老师能删作业', r.status_code == 302, str(r.status_code))

    print('\n3) 错题本一致性（全错卷 → 错题本应逐题对上）')
    r = s0.post(BASE + '/practice/build', data={'grade': '七年级', 'subject': '数学', 'choice': 5,
                                                'fill': 0, 'calc': 0, 'solve': 0, 'difficulty': ''},
                timeout=280, allow_redirects=False)
    did2 = None
    if '/practice/draft/' in r.headers.get('Location', ''):
        did2 = int(re.search(r'/practice/draft/(\d+)', r.headers['Location']).group(1))
        r = s0.post(BASE + '/practice/draft/%d/confirm' % did2, timeout=200, allow_redirects=False)
        loc = r.headers.get('Location', '')
        eid3 = int(re.search(r'/exam/(\d+)', loc).group(1)) if '/exam/' in loc else None
        if eid3:
            c = conn()
            qs = [x[0] for x in c.execute('SELECT question_id FROM answers WHERE exam_id=?', (eid3,)).fetchall()]
            c.close()
            r = s0.post(BASE + '/exam/%d/submit' % eid3,
                        json={'answers': {str(q): 'ZZZ' for q in qs}}, timeout=200, allow_redirects=False)
            chk('全错卷交卷成功', r.status_code == 302, str(r.status_code))
            c = conn()
            wrong_n = c.execute("""SELECT COUNT(*) n FROM answers WHERE exam_id=?
                                   AND verdict IN ('wrong','partial','blank')""", (eid3,)).fetchone()['n']
            c.close()
            page = s0.get(BASE + '/mistakes', timeout=120)
            mq = re.search(r'name="qids" value="([^"]*)"', page.text)
            listed = [x for x in mq.group(1).split(',') if x] if mq else []
            chk('错题本题数 = 判错题数', wrong_n == 5 and len(listed) == 5,
                'DB %d / 页面 %d' % (wrong_n, len(listed)))
            chk('错题本题目与本次判错一一对应', set(listed) == set(str(q) for q in qs),
                '页面 %s' % (listed[:3],))
            page_all = s0.get(BASE + '/result/%d' % eid3, timeout=60)
            chk('全错卷总分为 0', ('0.0' in page_all.text or '>0<' in page_all.text))
            c = conn()
            sc = c.execute('SELECT score FROM exams WHERE id=?', (eid3,)).fetchone()['score']
            c.close()
            chk('全错卷分数为 0', abs((sc or 0)) < 1e-6, str(sc))

    print('\n4) 8 人并发组卷')
    sess = {}
    for un in STUDENTS:
        s = requests.Session()
        s.post(BASE + '/login', data={'username': un, 'password': PW}, timeout=60)
        sess[un] = s
    res = []

    def worker(un):
        t0 = time.time()
        try:
            r = sess[un].post(BASE + '/practice/build',
                              data={'grade': '七年级', 'subject': '数学', 'choice': 3,
                                    'fill': 0, 'calc': 0, 'solve': 0, 'difficulty': ''},
                              timeout=280, allow_redirects=False)
            res.append((un, r.status_code, time.time() - t0, r.headers.get('Location', '')))
        except Exception as e:
            res.append((un, 'ERR', time.time() - t0, str(e)))

    ths = [threading.Thread(target=worker, args=(un,)) for un in STUDENTS]
    t0 = time.time()
    for th in ths:
        th.start()
    for th in ths:
        th.join()
    wall = time.time() - t0
    codes = [x[1] for x in res]
    chk('8 个并发请求全成功', codes.count(302) == 8, str(codes))
    chk('并发总耗时 < 60s', wall < 60, '%.1fs' % wall)
    chk('单请求最长 < 60s', max(x[2] for x in res) < 60, '%.1fs' % max(x[2] for x in res))
    d_ids = [re.search(r'/practice/draft/(\d+)', x[3]).group(1) for x in res if '/practice/draft/' in x[3]]
    chk('8 份草稿各自独立', len(set(d_ids)) == len(d_ids) == 8, '%d 个' % len(set(d_ids)))
    # 并发下不能串题：每份草稿都不为同一组题
    c = conn()
    sets = []
    for d in d_ids:
        row = c.execute('SELECT question_ids FROM paper_drafts WHERE id=?', (int(d),)).fetchone()
        sets.append(row['question_ids'] if row else '')
    c.close()
    chk('并发草稿内容不串', len(set(sets)) == len(sets), '%d/%d 唯一' % (len(set(sets)), len(sets)))

    print('\n4) 并发访问资源库/首页')
    stats = {'200': 0, 'ERR': 0}

    def getter(un, path):
        try:
            r = sess[un].get(BASE + path, timeout=120)
            if r.status_code == 200:
                stats['200'] += 1
            else:
                stats['ERR'] += 1
        except Exception:
            stats['ERR'] += 1

    ths = []
    for un in STUDENTS:
        for p in ('/home', '/library', '/history'):
            ths.append(threading.Thread(target=getter, args=(un, p)))
    t0 = time.time()
    for th in ths:
        th.start()
    for th in ths:
        th.join()
    w2 = time.time() - t0
    chk('24 个并发页面请求全 200', stats['200'] == 24, '%s 用时 %.1fs' % (stats, w2))

    print('\n清理')
    cleanup()

    print('\n结果：通过 %d，问题 %d' % (ok, fail))
    for b in bad:
        print('  ·', b)
    return 0 if fail == 0 else 1


def cleanup():
    """按用户名前缀兜底清理（含历史残留），清理后自检"""
    c = conn()
    where = ("username GLOB 'op_s_*' OR username GLOB 'op_t_*'")
    ids = [r['id'] for r in c.execute('SELECT id FROM users WHERE ' + where)]
    if not ids:
        c.close()
        return
    ph = ','.join('?' * len(ids))
    for tb, col in (('homework', 'student_id'), ('paper_drafts', 'user_id')):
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


if __name__ == '__main__':
    try:
        rc = main()
    finally:
        try:
            cleanup()
        except Exception as e:
            print('  [!!] 清理失败：%s' % e)
    sys.exit(rc)

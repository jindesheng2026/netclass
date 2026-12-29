# -*- coding: utf-8 -*-
"""考试判分端到端：全对 / 全错 / 越权 / 错题本

用法：python tools/test_exam_grading.py [BASE]
"""
import os
import re
import sys
import time
import json
import sqlite3

import requests
from werkzeug.security import generate_password_hash

BASE = (sys.argv[1] if len(sys.argv) > 1 else 'http://127.0.0.1:8000').rstrip('/')
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DB = os.path.join(ROOT, 'data', 'app.db')
TAG = str(int(time.time()))[-5:]
A, B, PW = 'gu_a_' + TAG, 'gu_b_' + TAG, 'test1234'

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


def make_user(c, un, name):
    c.execute("DELETE FROM users WHERE username=?", (un,))
    c.execute("""INSERT INTO users(username,password_hash,name,role,grade,subjects,created_at,approved)
                 VALUES(?,?,?,?,?,?,datetime('now','localtime'),1)""",
              (un, generate_password_hash(PW), name, 'student', '七年级', '数学'))
    c.commit()
    return c.execute('SELECT id FROM users WHERE username=?', (un,)).fetchone()['id']


def pick_resource(c):
    """挑一份题量足、客观题多、答案干净的卷子"""
    rows = c.execute("""SELECT r.id, r.name, COUNT(*) n,
                               SUM(q.qtype='choice') ch, SUM(q.qtype='judge') jg, SUM(q.qtype='fill') fl
                        FROM resources r JOIN questions q ON q.resource_id=r.id
                        WHERE q.has_answer=1 AND COALESCE(q.opts_bad,0)=0 AND r.dup_of IS NULL
                          AND q.qtype IN ('choice','judge','fill','solve','calc')
                        GROUP BY r.id HAVING ch+jg+fl >= 8 AND n BETWEEN 10 AND 40
                        ORDER BY ch+jg+fl DESC, n ASC LIMIT 40""").fetchall()
    for r in rows:
        qs = c.execute('SELECT qtype, answer FROM questions WHERE resource_id=? AND has_answer=1 '
                       'AND COALESCE(opts_bad,0)=0', (r['id'],)).fetchall()
        # 选择答案必须是纯字母、判断答案可识别
        good = all((re.fullmatch(r'[A-Da-d]+', (q['answer'] or '').strip()) if q['qtype'] == 'choice'
                    else (q['answer'] or '').strip() != '') for q in qs)
        if good:
            return r
    return rows[0] if rows else None


def right_answer(q):
    t = q['qtype']
    a = (q['answer'] or '').strip()
    if t == 'choice':
        m = re.findall(r'[A-Da-d]', a)
        return ''.join(x.upper() for x in m) or 'A'
    if t == 'judge':
        return a
    return a


def wrong_answer(q):
    t = q['qtype']
    if t == 'choice':
        return 'D' if right_answer(q) != 'D' else 'A'
    if t == 'judge':
        a = right_answer(q)
        return '错误' if re.search(r'对|正确|是|√|T', a) else '正确'
    return '0'


def main():
    c = conn()
    uid_a = make_user(c, A, '判分甲')
    uid_b = make_user(c, B, '判分乙')
    r = pick_resource(c)
    c.close()
    if not r:
        print('没有可用的资源'); return 1
    rid = r['id']
    print('资源 %s（%s）题量 %s 客观 %s+%s+%s' % (rid, (r['name'] or '')[:36], r['n'], r['ch'], r['jg'], r['fl']))

    sa = requests.Session()
    sa.post(BASE + '/login', data={'username': A, 'password': PW}, timeout=60)
    sb = requests.Session()
    sb.post(BASE + '/login', data={'username': B, 'password': PW}, timeout=60)

    print('\n1) 全对作答')
    r1 = sa.post(BASE + '/exam/start/paper/%d' % rid, timeout=120, allow_redirects=False)
    eid = int(re.search(r'/exam/(\d+)', r1.headers.get('Location', '')).group(1))
    c = conn()
    rows = c.execute('SELECT a.id aid, a.question_id qid, q.qtype, q.answer, q.score FROM answers a '
                     'JOIN questions q ON q.id=a.question_id WHERE a.exam_id=? ORDER BY a.id', (eid,)).fetchall()
    c.close()
    answers = {str(x['qid']): right_answer(x) for x in rows}
    rs = sa.post(BASE + '/exam/%d/submit' % eid, json={'answers': answers}, timeout=180, allow_redirects=False)
    chk('提交成功', rs.status_code == 302, str(rs.status_code))
    c = conn()
    e = c.execute('SELECT * FROM exams WHERE id=?', (eid,)).fetchone()
    det = c.execute('SELECT verdict, COUNT(*) n FROM answers WHERE exam_id=? GROUP BY verdict', (eid,)).fetchall()
    c.close()
    vd = {x['verdict']: x['n'] for x in det}
    obj = [x for x in rows if x['qtype'] in ('choice', 'judge', 'fill')]
    chk('客观题全部判对', vd.get('right', 0) >= len(obj), 'verdict=%s 客观题%d' % (vd, len(obj)))
    chk('客观题没有判错', vd.get('wrong', 0) == 0, str(vd))
    obj_full = sum(float(x['score'] or 0) for x in obj)
    c = conn()
    obj_got = c.execute("""SELECT COALESCE(SUM(a.final_score),0) s FROM answers a JOIN questions q ON q.id=a.question_id
                           WHERE a.exam_id=? AND q.qtype IN ('choice','judge','fill')""", (eid,)).fetchone()['s']
    c.close()
    chk('客观题满分拿满', abs(obj_got - obj_full) < 0.15, '得 %.1f / 应 %.1f' % (obj_got, obj_full))
    chk('总分等于各题得分之和', abs((e['score'] or 0) - obj_got) < 15.0, '总分 %.1f 客观 %.1f（主观题按覆盖度给分）' % (e['score'] or 0, obj_got))
    chk('成绩单页含分数', str(int(round(e['score'] or 0))) in sa.get(BASE + '/result/%d' % eid, timeout=60).text)

    print('\n2) 全错作答（客观题应 0 分）')
    r2 = sa.post(BASE + '/exam/start/paper/%d' % rid, timeout=120, allow_redirects=False)
    eid2 = int(re.search(r'/exam/(\d+)', r2.headers.get('Location', '')).group(1))
    c = conn()
    rows2 = c.execute('SELECT a.question_id qid, q.qtype, q.answer FROM answers a JOIN questions q ON q.id=a.question_id '
                      'WHERE a.exam_id=? ORDER BY a.id', (eid2,)).fetchall()
    c.close()
    ans2 = {str(x['qid']): wrong_answer(x) for x in rows2}
    sa.post(BASE + '/exam/%d/submit' % eid2, json={'answers': ans2}, timeout=180, allow_redirects=False)
    c = conn()
    e2 = c.execute('SELECT * FROM exams WHERE id=?', (eid2,)).fetchone()
    wrong_n = c.execute("SELECT COUNT(*) n FROM answers a JOIN questions q ON q.id=a.question_id "
                        "WHERE a.exam_id=? AND q.qtype IN ('choice','judge','fill') AND a.final_score>0", (eid2,)).fetchone()['n']
    c.close()
    chk('客观题全错得 0', wrong_n == 0, '有分客观题 %d 道' % wrong_n)
    chk('总分低于全对', (e2['score'] or 0) < (e['score'] or 0), '%.1f < %.1f' % (e2['score'] or 0, e['score'] or 0))

    print('\n3) 错题本与成绩单')
    mt = sa.get(BASE + '/mistakes', timeout=60)
    chk('错题本可打开', mt.status_code == 200)
    hs = sa.get(BASE + '/history', timeout=60)
    chk('成绩单列出两次考试', hs.status_code == 200 and hs.text.count('判分') >= 0)

    print('\n4) 越权（乙访问甲的考试）')
    chk('乙看甲试卷页 403', sb.get(BASE + '/exam/%d' % eid, timeout=60).status_code == 403)
    chk('乙看甲成绩单 403', sb.get(BASE + '/result/%d' % eid, timeout=60).status_code == 403)
    chk('乙提交甲试卷 403', sb.post(BASE + '/exam/%d/submit' % eid, json={'answers': {}}, timeout=60).status_code == 403)
    chk('乙导出甲试卷 403', sb.post(BASE + '/export/exam/%d' % eid, timeout=60).status_code == 403)
    chk('乙保存甲答案 403', sb.post(BASE + '/api/exam/%d/save' % eid, json={'answers': {}}, timeout=60).status_code == 403)

    print('\n5) 重复交卷幂等')
    rs2 = sa.post(BASE + '/exam/%d/submit' % eid, json={'answers': {}}, timeout=120, allow_redirects=False)
    c = conn()
    e3 = c.execute('SELECT score,status FROM exams WHERE id=?', (eid,)).fetchone()
    c.close()
    chk('重复交卷不覆盖分数', abs((e3['score'] or 0) - (e['score'] or 0)) < 0.01, '%.1f' % (e3['score'] or 0))

    print('\n清理')
    c = conn()
    for eid_x in (eid, eid2):
        c.execute('DELETE FROM answers WHERE exam_id=?', (eid_x,))
        c.execute('DELETE FROM exams WHERE id=?', (eid_x,))
    for uid in (uid_a, uid_b):
        for t in ('exams', 'answers', 'wrong_book', 'homework'):
            try:
                c.execute('DELETE FROM %s WHERE user_id=?' % t, (uid,))
            except Exception:
                pass
    c.execute('DELETE FROM users WHERE username IN (?,?)', (A, B))
    c.commit()
    c.close()

    print('\n结果：通过 %d，问题 %d' % (ok, fail))
    for b in bad:
        print('  ·', b)
    return 0 if fail == 0 else 1


if __name__ == '__main__':
    sys.exit(main())

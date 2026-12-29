# -*- coding: utf-8 -*-
"""学员端业务闭环：选卷 → 开考 → 自动保存 → 交卷判分 → 成绩单 → 错题本 → 重做

判分正确性用题库已知答案做对照：选择题按标准答案提交，应判为对并拿满该题分。

用法：python tools/audit_flow.py [BASE]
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
TAG = 'flw' + str(int(time.time()))[-5:]
STU, TCH, PW = 'stu_' + TAG, 'tch_' + TAG, 'test1234'

ok = fail = 0
issues = []


def chk(name, cond, extra=''):
    global ok, fail
    if cond:
        ok += 1
        print('  [OK]   %s %s' % (name, extra))
    else:
        fail += 1
        issues.append('%s %s' % (name, extra))
        print('  [FAIL] %s %s' % (name, extra))


def conn():
    c = sqlite3.connect(DB)
    c.row_factory = sqlite3.Row
    return c


def main():
    print('BASE=%s TAG=%s' % (BASE, TAG))
    c = conn()
    c.execute("DELETE FROM users WHERE username IN (?,?)", (STU, TCH))
    for un, nm, role in ((STU, '闭环学员', 'student'), (TCH, '闭环老师', 'teacher')):
        c.execute("""INSERT INTO users(username,password_hash,name,role,grade,subjects,created_at,approved)
                     VALUES(?,?,?,?,?,?,datetime('now','localtime'),1)""",
                  (un, generate_password_hash(PW), nm, role, '八年级', '数学'))
    c.commit()
    me = c.execute('SELECT id FROM users WHERE username=?', (STU,)).fetchone()['id']
    # 挑一份题量适中、答案完整的卷子
    rid = c.execute("""SELECT r.id FROM resources r JOIN questions q ON q.resource_id=r.id
                       WHERE q.has_answer=1 AND COALESCE(q.opts_bad,0)=0
                       GROUP BY r.id HAVING COUNT(*) BETWEEN 8 AND 30
                       ORDER BY COUNT(*) DESC LIMIT 1""").fetchone()['id']
    c.close()
    print('资源 rid=%s' % rid)

    s = requests.Session()
    s.post(BASE + '/login', data={'username': STU, 'password': PW}, timeout=60, allow_redirects=True)

    print('\n1) 打开资料与试卷页')
    r = s.get(BASE + '/library', params={'grade': '八年级', 'subject': '数学'}, timeout=90)
    chk('资料库 200', r.status_code == 200)
    r = s.get('%s/paper/%d' % (BASE, rid), timeout=120)
    chk('试卷页 200', r.status_code == 200, '%d 字节' % len(r.content))

    print('\n2) 开考')
    r = s.post('%s/exam/start/paper/%d' % (BASE, rid), timeout=180, allow_redirects=False)
    loc = r.headers.get('Location', '')
    chk('开考跳考试页', r.status_code == 302 and '/exam/' in loc, loc)
    eid = int(re.search(r'/exam/(\d+)', loc).group(1)) if '/exam/' in loc else None
    if not eid:
        return report()
    r = s.get('%s/exam/%d' % (BASE, eid), timeout=120)
    chk('考试页 200', r.status_code == 200)
    qids = [int(x) for x in re.findall(r'data-qid="(\d+)"', r.text)]
    qids = list(dict.fromkeys(qids))
    chk('页面上有题', len(qids) >= 5, '%d 题' % len(qids))

    c = conn()
    qs = {q['id']: q for q in c.execute(
        'SELECT * FROM questions WHERE id IN (%s)' % ','.join('?' * len(qids)), qids)}
    c.close()
    choice = [q for q in qs.values() if q['qtype'] == 'choice' and q['answer']]
    judge = [q for q in qs.values() if q['qtype'] == 'judge' and q['answer']]

    print('\n3) 自动保存')
    sample = qids[:3]
    payload = {'answers': {str(q): 'A' for q in sample}}
    r = s.post('%s/api/exam/%d/save' % (BASE, eid), json=payload, timeout=60)
    chk('保存接口 200', r.status_code == 200, r.text[:80])
    c = conn()
    n = c.execute('SELECT COUNT(*) n FROM answers WHERE exam_id=? AND COALESCE(user_answer,\'\')<>\'\'', (eid,)).fetchone()['n']
    c.close()
    chk('答案落库', n >= len(sample), '%d 条' % n)

    print('\n4) 按标准答案交卷（选择题）')
    answers = {}
    for q in choice:
        ans = re.sub(r'[^A-H]', '', str(q['answer']).upper())
        if ans:
            answers[str(q['id'])] = ans[0]
    for q in judge:
        a = str(q['answer'])
        answers[str(q['id'])] = '正确' if ('对' in a or '正确' in a or 'T' in a.upper()) else '错误'
    need = sum(float(qs[int(k)]['score']) for k in answers) if answers else 0
    r = s.post('%s/exam/%d/submit' % (BASE, eid), json={'answers': answers}, timeout=180)
    chk('交卷成功', r.status_code == 200 or r.status_code == 302, str(r.status_code))
    c = conn()
    e = c.execute('SELECT * FROM exams WHERE id=?', (eid,)).fetchone()
    stats = c.execute("""SELECT verdict, COUNT(*) n, SUM(COALESCE(auto_score,0)) s
                         FROM answers WHERE exam_id=? GROUP BY verdict""", (eid,)).fetchall()
    c.close()
    chk('状态已交卷', e['status'] == 'done')
    got = (e['auto_score'] or 0)
    chk('客观题给分≥提交题分值', got >= need - 0.01,
        '得 %.1f / 应得 %.1f，总分满分 %.1f' % (got, need, e['total_score']))
    vt = {r['verdict']: r['n'] for r in stats}
    chk('判为“对”的数量≈作答数', vt.get('right', 0) >= max(1, len(answers) - 2), str(vt))

    print('\n5) 成绩单 / 错题本 / 重做')
    r = s.get('%s/result/%d' % (BASE, eid), timeout=120)
    chk('成绩单 200', r.status_code == 200)
    chk('成绩单含得分', ('%.1f' % got) in r.text or str(int(round(got))) in r.text)
    r = s.get(BASE + '/history', timeout=90)
    chk('成绩单列表 200', r.status_code == 200 and str(eid) in r.text)
    r = s.get(BASE + '/mistakes', timeout=90)
    chk('错题本 200', r.status_code == 200)
    r = s.post(BASE + '/exam/%d/submit' % eid, json={'answers': {}}, timeout=60, allow_redirects=False)
    chk('重复交卷不报错', r.status_code in (302, 200))

    print('\n6) 越权：别人看我的成绩')
    o = requests.Session()
    o.post(BASE + '/login', data={'username': TCH, 'password': PW}, timeout=60, allow_redirects=True)
    r = o.get('%s/result/%d' % (BASE, eid), timeout=90, allow_redirects=False)
    chk('老师可查看学员成绩', r.status_code == 200)
    r = s.get('%s/result/%d' % (BASE, eid + 999999), timeout=60)
    chk('不存在成绩给 404', r.status_code == 404, str(r.status_code))

    print('\n7) 导出考试卷')
    r = s.post('%s/export/exam/%d' % (BASE, eid), timeout=180, allow_redirects=False)
    chk('学员导出考试卷被拒(设计如此)', r.status_code == 403, str(r.status_code))
    r = o.post('%s/export/exam/%d' % (BASE, eid), timeout=180, allow_redirects=False)
    chk('老师导出考试卷可下载', r.status_code in (200, 302), str(r.status_code))

    print('\n8) 作业流程')
    r = o.post(BASE + '/homework/new', data={'student_id': me, 'title': '闭环测试作业', 'grade': '八年级', 'subject': '数学', 'qcount': 10},
               timeout=120, allow_redirects=True)
    chk('老师布置作业', r.status_code == 200)
    c = conn()
    hw = c.execute('SELECT * FROM homework WHERE student_id=? ORDER BY id DESC LIMIT 1', (me,)).fetchone()
    c.close()
    chk('作业落库', hw is not None, hw['title'] if hw else '无')
    if hw:
        r = s.get(BASE + '/homework', timeout=90)
        chk('学员看到作业', r.status_code == 200 and '闭环测试作业' in r.text)
        r = s.post('%s/homework/%d/start' % (BASE, hw['id']), timeout=120, allow_redirects=False)
        chk('作业可开考', r.status_code == 302, str(r.status_code))

    return report()


def cleanup():
    c = conn()
    uids = [r['id'] for r in c.execute('SELECT id FROM users WHERE username IN (?,?)', (STU, TCH))]
    if uids:
        q = ','.join('?' * len(uids))
        c.execute('DELETE FROM answers WHERE exam_id IN (SELECT id FROM exams WHERE user_id IN (%s))' % q, uids)
        c.execute('DELETE FROM exams WHERE user_id IN (%s)' % q, uids)
        c.execute('DELETE FROM homework WHERE student_id IN (%s)' % q, uids)
        c.execute('DELETE FROM users WHERE id IN (%s)' % q, uids)
    c.commit()
    c.close()


def report():
    cleanup()
    print('\n结果：通过 %d，失败 %d' % (ok, fail))
    for i in issues:
        print('  失败：', i)
    return 0 if fail == 0 else 1


if __name__ == '__main__':
    try:
        sys.exit(main())
    except SystemExit:
        raise
    except Exception as e:
        import traceback
        traceback.print_exc()
        cleanup()
        sys.exit(2)

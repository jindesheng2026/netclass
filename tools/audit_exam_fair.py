# -*- coding: utf-8 -*-
"""考试公平性 + 会话安全探测

1. 学员开考后，能不能直接打开 /q/<题号> 看到答案（抄答案通道）
2. 会话 cookie 有没有 HttpOnly / SameSite
3. 交卷后能不能改分（重复提交）
用法：python tools/audit_exam_fair.py
"""
import json
import os
import re
import sqlite3
import sys

import requests
from werkzeug.security import generate_password_hash

BASE = 'http://127.0.0.1:8000'
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DB = os.path.join(ROOT, 'data', 'app.db')

ok = fail = 0
T, S = 'fair_t', 'fair_s'
PW = 'test123456'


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
    uid = None
    try:
        for un, role in ((T, 'teacher'), (S, 'student')):
            c.execute('DELETE FROM users WHERE username=?', (un,))
            c.execute("INSERT INTO users(username,password_hash,name,role,grade,subjects,created_at,approved)"
                      ' VALUES(?,?,?,?,?,?,?,1)', (un, generate_password_hash(PW), '公平测试' + role,
                                                  role, '九年级', '数学', '2026-12-03 23:50:00'))
        uid = c.execute("SELECT id FROM users WHERE username=?", (S,)).fetchone()['id']
        c.commit()

        st = requests.Session()
        st.post(BASE + '/login', data={'username': T, 'password': PW},
                headers={'CF-Connecting-IP': '203.0.113.71'}, timeout=20, allow_redirects=False)
        ss = requests.Session()
        r = ss.post(BASE + '/login', data={'username': S, 'password': PW},
                    headers={'CF-Connecting-IP': '203.0.113.72'}, timeout=20, allow_redirects=False)
        chk('学员登录成功', r.status_code == 302)
        setc = r.headers.get('Set-Cookie') or ''
        print('   Set-Cookie: %s' % (setc[:160] or '(响应里下发的 cookie 不在这次)'))
        chk('会话 cookie 带 HttpOnly', 'HttpOnly' in setc or 'HttpOnly' in (ss.cookies and ''),
            setc[:100])
        chk('会话 cookie 带 SameSite', 'SameSite' in setc, setc[:100])

        print('\n== 开考一份现成的卷')
        # 找一张可开考、九年级数学的卷
        r = c.execute("""SELECT r.id, r.question_count FROM resources r
                         WHERE r.dup_of IS NULL AND r.subject='数学' AND r.grade='九年级'
                         AND r.answer_count>=10 ORDER BY r.id DESC LIMIT 1""").fetchone()
        rid = r['id']
        r = ss.post(BASE + '/exam/start/paper/%d' % rid, timeout=60, allow_redirects=False)
        chk('开考返回 302', r.status_code == 302, str(r.status_code))
        loc = r.headers.get('Location') or ''
        m = re.search(r'/exam/(\d+)', loc)
        chk('跳到考试页', bool(m), loc[:60])
        if not m:
            return 1
        eid = int(m.group(1))
        e = c.execute('SELECT * FROM exams WHERE id=?', (eid,)).fetchone()
        ids = json.loads(e['question_ids']) if e else []
        chk('考卷有题', bool(ids), '%d 题' % len(ids))

        print('\n== 考试中查题号看答案')
        qid = ids[0]
        ans = c.execute('SELECT answer, analysis, has_answer FROM questions WHERE id=?', (qid,)).fetchone()
        r = ss.get(BASE + '/q/%d' % qid, timeout=20)
        has_ans_box = '答案与解析' in r.text
        chk('学员能打开题目详情', r.status_code == 200, str(r.status_code))
        chk('详情页里有答案区', has_ans_box, '答案区出现' if has_ans_box else '无')
        chk('提示考试中不能看答案', '在你正在做的考试里' in r.text)
        chk('页面里没有答案块', '<b>答案：</b>' not in r.text)
        chk('页面里没有解析块', '<b>解析：</b>' not in r.text)

        print('\n== 考试页本身不露答案')
        r = ss.get(BASE + '/exam/%d' % eid, timeout=30)
        chk('考试页 200', r.status_code == 200)
        if ans and (ans['answer'] or '').strip() and len(ans['answer'].strip()) >= 2:
            chk('考试页不出现该题答案', ans['answer'].strip()[:12] not in r.text,
                '答案漏在考试页' if ans['answer'].strip()[:12] in r.text else '')

        print('\n== 交卷后重复提交')
        payload = {('a_%d' % q): 'A' for q in ids}
        r = ss.post(BASE + '/exam/%d/submit' % eid, data=payload, timeout=60, allow_redirects=False)
        chk('交卷 302', r.status_code == 302, str(r.status_code))
        e1 = c.execute('SELECT status, score FROM exams WHERE id=?', (eid,)).fetchone()
        chk('状态变 done', e1['status'] == 'done', e1['status'])
        r = ss.post(BASE + '/exam/%d/submit' % eid, data=payload, timeout=30, allow_redirects=False)
        r2 = ss.post(BASE + '/exam/%d/save' % eid, data=payload, timeout=30)
        e2 = c.execute('SELECT status, score FROM exams WHERE id=?', (eid,)).fetchone()
        chk('重复交卷不改成绩', e2['score'] == e1['score'], '%s → %s' % (e1['score'], e2['score']))
        chk('重复交卷不报 500', r.status_code in (302, 403, 404), str(r.status_code))

        print('\n== 交卷后答案恢复可见')
        r = ss.get(BASE + '/q/%d' % qid, timeout=20)
        chk('交卷后能看答案', '<b>答案：</b>' in r.text)
        chk('交卷后不再提示考试中', '在你正在做的考试里' not in r.text)
        rt = st.get(BASE + '/q/%d' % qid, timeout=20)
        chk('老师始终能看答案', '<b>答案：</b>' in rt.text)
    finally:
        if uid:
            for e in c.execute('SELECT id FROM exams WHERE user_id=?', (uid,)).fetchall():
                c.execute('DELETE FROM answers WHERE exam_id=?', (e['id'],))
                c.execute('DELETE FROM exams WHERE id=?', (e['id'],))
        c.execute('DELETE FROM login_events WHERE user_id IN (SELECT id FROM users WHERE username IN (?,?))', (T, S))
        c.execute('DELETE FROM users WHERE username IN (?,?)', (T, S))
        c.commit()
        c.close()
        print('\n清理完成')

    print('\n结果：%d 通过 / %d 失败' % (ok, fail))
    return 1 if fail else 0


if __name__ == '__main__':
    sys.exit(main())

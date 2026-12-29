# -*- coding: utf-8 -*-
"""学员学习闭环 + 老师计划/排课/作业闭环

临时建 1 老师 + 1 学员，测完删。用法：python tools/audit_learn.py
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
PW = 'test123456'
T, S = 'learn_t', 'learn_s'
ok = fail = 0


def chk(name, cond, extra=''):
    global ok, fail
    if cond:
        ok += 1
        print('  [OK] %s %s' % (name, extra))
    else:
        fail += 1
        print('  [NG] %s %s' % (name, extra))


def main():
    c = sqlite3.connect(DB, timeout=30)
    c.row_factory = sqlite3.Row
    ids = {}
    pid = hid = did = eid = None
    try:
        for un, role in ((T, 'teacher'), (S, 'student')):
            c.execute('DELETE FROM users WHERE username=?', (un,))
            c.execute("INSERT INTO users(username,password_hash,name,role,grade,subjects,created_at,approved,disabled)"
                      ' VALUES(?,?,?,?,?,?,?,1,0)',
                      (un, generate_password_hash(PW), '闭环' + un, role,
                       '八年级', '数学' if role == 'student' else '', '2026-12-03 23:40:00'))
            ids[un] = c.execute('SELECT id FROM users WHERE username=?', (un,)).fetchone()['id']
        c.commit()
        sid = ids[S]

        st = requests.Session()
        st.post(BASE + '/login', data={'username': T, 'password': PW},
                headers={'CF-Connecting-IP': '198.51.100.61'}, timeout=20)
        ss = requests.Session()
        ss.post(BASE + '/login', data={'username': S, 'password': PW},
                headers={'CF-Connecting-IP': '198.51.100.62'}, timeout=20)

        print('== 1. 专项训练（drill → 草稿 → 换题 → 开考 → 交卷 → 讲评）')
        chk('drill 页 200', ss.get(BASE + '/drill?grade=八年级&subject=数学', timeout=30).status_code == 200)
        r = ss.post(BASE + '/exam/start/drill',
                    data={'grade': '八年级', 'subject': '数学', 'count': 5, 'difficulty': ''},
                    allow_redirects=False, timeout=60)
        chk('生成草稿 302', r.status_code == 302, str(r.status_code))
        loc = r.headers.get('Location') or ''
        chk('跳到预览页', '/practice/draft/' in loc, loc)
        did = int(loc.rstrip('/').split('/')[-1])
        r = ss.get(BASE + loc, timeout=30)
        chk('预览页 200', r.status_code == 200)
        d0 = c.execute('SELECT question_ids FROM paper_drafts WHERE id=?', (did,)).fetchone()['question_ids']
        n0 = len(json.loads(d0))
        chk('草稿有题', 3 <= n0 <= 5, '%d 题' % n0)
        r = ss.post(BASE + '/practice/draft/%d/swap' % did, data={'pos': '0'},
                    allow_redirects=False, timeout=60)
        d1 = c.execute('SELECT question_ids FROM paper_drafts WHERE id=?', (did,)).fetchone()['question_ids']
        chk('换题成功', r.status_code == 302 and json.loads(d1)[0] != json.loads(d0)[0],
            '%s → %s' % (json.loads(d0)[0], json.loads(d1)[0]))
        r = ss.post(BASE + '/practice/draft/%d/confirm' % did, allow_redirects=False, timeout=60)
        chk('确认成卷 302', r.status_code == 302, str(r.status_code))
        loc = r.headers.get('Location') or ''
        chk('跳到考试页', '/exam/' in loc, loc)
        eid = int(loc.rstrip('/').split('/')[-1])
        r = ss.get(BASE + loc, timeout=30)
        chk('考试页 200', r.status_code == 200)
        ex = c.execute('SELECT * FROM exams WHERE id=?', (eid,)).fetchone()
        chk('卷子归学员', ex['user_id'] == sid, 'uid=%s' % ex['user_id'])
        qids = json.loads(ex['question_ids'])
        chk('题数与草稿一致', len(qids) == n0, '%d' % len(qids))
        chk('草稿已删', c.execute('SELECT COUNT(*) FROM paper_drafts WHERE id=?', (did,)).fetchone()[0] == 0)
        ans = {str(q): 'A' for q in qids}
        r = ss.post(BASE + '/api/exam/%d/save' % eid, json=ans, timeout=20)
        chk('自动保存 ok', r.json().get('ok') is True)
        r = ss.post(BASE + '/exam/%d/submit' % eid, json={'answers': ans}, allow_redirects=False, timeout=60)
        chk('交卷 302', r.status_code == 302, str(r.status_code))
        r = ss.get(BASE + '/result/%d' % eid, timeout=60)
        chk('讲评页 200', r.status_code == 200)
        ex = c.execute('SELECT status, score FROM exams WHERE id=?', (eid,)).fetchone()
        chk('已判分', ex['status'] == 'done' and ex['score'] is not None, 'score=%s' % ex['score'])

        print('== 2. 学员其它入口')
        chk('错题本 200', ss.get(BASE + '/mistakes', timeout=60).status_code == 200)
        r = ss.get(BASE + '/history', timeout=60)
        chk('学情 200', r.status_code == 200)
        chk('学情里有这场', '专项训练' in r.text or str(eid) in r.text)
        chk('智能组卷页 200', ss.get(BASE + '/practice/build', timeout=30).status_code == 200)
        chk('压轴题页 200', ss.get(BASE + '/challenge?grade=八年级&subject=数学', timeout=60).status_code == 200)
        chk('计算页 200', ss.get(BASE + '/calc', timeout=30).status_code == 200)
        chk('知识点页 200', ss.get(BASE + '/topics', timeout=30).status_code == 200)
        r = ss.get(BASE + '/api/topics?grade=八年级&subject=数学', timeout=30)
        chk('知识点接口 JSON', r.status_code == 200 and isinstance(r.json(), list), '%d 个' % len(r.json()))
        chk('我的计划 200', ss.get(BASE + '/myplan', timeout=30).status_code == 200)

        print('== 3. 智能组卷 → 放弃')
        r = ss.post(BASE + '/practice/build',
                    data={'grade': '八年级', 'subject': '数学', 'choice': '3', 'fill': '2',
                          'calc': '0', 'solve': '0'}, allow_redirects=False, timeout=90)
        chk('组卷 302', r.status_code == 302, str(r.status_code))
        loc = r.headers.get('Location') or ''
        chk('到预览页', '/practice/draft/' in loc, loc)
        did2 = int(loc.rstrip('/').split('/')[-1])
        cfg = c.execute('SELECT config FROM paper_drafts WHERE id=?', (did2,)).fetchone()['config']
        chk('配额记进草稿', json.loads(cfg).get('choice') == 3, cfg)
        r = ss.post(BASE + '/practice/draft/%d/del' % did2, allow_redirects=False, timeout=20,
                    headers={'X-Requested-With': 'fetch'})
        chk('放弃草稿返回 JSON', r.status_code == 200 and r.json().get('ok') is True)
        chk('草稿已删', c.execute('SELECT COUNT(*) FROM paper_drafts WHERE id=?', (did2,)).fetchone()[0] == 0)

        print('== 4. 老师建计划 / 排课 / 登记')
        r = st.post(BASE + '/plan/new',
                    data={'student_id': sid, 'grade': '八年级', 'subject': '数学',
                          'total_lessons': '20', 'price': '200', 'title': '闭环测试计划',
                          'start_date': '2026-12-04'}, allow_redirects=False, timeout=30)
        chk('建计划 302', r.status_code == 302, str(r.status_code))
        pid = c.execute('SELECT MAX(id) FROM plans WHERE student_id=?', (sid,)).fetchone()[0]
        chk('计划入库', pid is not None)
        r = st.get(BASE + '/plan/%d' % pid, timeout=30)
        chk('计划详情 200', r.status_code == 200)
        r = st.post(BASE + '/plan/%d' % pid, data={'action': 'lesson', 'date': '2026-12-04', 'hours': '2'},
                    allow_redirects=False, timeout=30)
        chk('登记上课 302', r.status_code == 302)
        n = c.execute('SELECT COUNT(*) FROM plan_records WHERE plan_id=?', (pid,)).fetchone()[0]
        chk('流水 +1', n >= 1, '%d' % n)
        st.post(BASE + '/plan/%d' % pid, data={'action': 'payment', 'date': '2026-12-04', 'amount': '400'},
                allow_redirects=False, timeout=30)
        n2 = c.execute('SELECT COUNT(*) FROM plan_records WHERE plan_id=?', (pid,)).fetchone()[0]
        chk('收款 +1', n2 == n + 1)
        r = st.get(BASE + '/plan/calendar', timeout=30)
        chk('排课日历 200', r.status_code == 200)
        r = st.post(BASE + '/plan/calendar/add',
                    data={'plan_id': pid, 'weekday': '3', 'start_time': '16:00', 'hours': '2',
                          'start_week': '2026-12-07'}, allow_redirects=False, timeout=30)
        chk('排课 302', r.status_code == 302)
        ns = c.execute('SELECT COUNT(*) FROM schedules WHERE plan_id=?', (pid,)).fetchone()[0]
        chk('排课入库', ns == 1, '%d' % ns)
        r = st.get(BASE + '/myplan', allow_redirects=False, timeout=30)
        chk('老师访问 myplan 跳计划页', r.status_code == 302)
        r = ss.get(BASE + '/plan/%d' % pid, allow_redirects=False, timeout=20)
        chk('学员打不开计划详情', r.status_code in (302, 403), str(r.status_code))
        r = ss.post(BASE + '/plan/calendar/add', data={'plan_id': pid, 'weekday': '4'},
                    allow_redirects=False, timeout=20)
        chk('学员不能排课', r.status_code in (302, 403), str(r.status_code))
        ns2 = c.execute('SELECT COUNT(*) FROM schedules WHERE plan_id=?', (pid,)).fetchone()[0]
        chk('排课没被学员加上', ns2 == 1)

        print('== 5. 老师布置作业 → 学员做 → 回填')
        r = st.post(BASE + '/homework/new',
                    data={'student_id': sid, 'grade': '八年级', 'subject': '数学', 'qcount': '5',
                          'difficulty': '', 'due_date': '2026-12-10', 'note': '闭环测试'}, allow_redirects=False,
                    timeout=30)
        chk('布置作业 302', r.status_code == 302)
        hid = c.execute('SELECT MAX(id) FROM homework WHERE student_id=?', (sid,)).fetchone()[0]
        chk('作业入库', hid is not None)
        r = ss.get(BASE + '/homework', timeout=30)
        chk('学员看到作业', '闭环测试' in r.text or '数学' in r.text)
        r = ss.post(BASE + '/homework/%d/start' % hid, allow_redirects=False, timeout=60)
        chk('开始作业 302', r.status_code == 302, str(r.status_code))
        hw = c.execute('SELECT * FROM homework WHERE id=?', (hid,)).fetchone()
        chk('作业变 doing', hw['status'] == 'doing', hw['status'])
        heid = hw['exam_id']
        chk('作业挂上考试', bool(heid))
        hexam = c.execute('SELECT * FROM exams WHERE id=?', (heid,)).fetchone()
        chk('作业卷归学员', hexam['user_id'] == sid, 'uid=%s' % hexam['user_id'])
        hq = json.loads(hexam['question_ids'])
        hans = {str(q): 'A' for q in hq}
        r = ss.post(BASE + '/exam/%d/submit' % heid, json={'answers': hans}, allow_redirects=False, timeout=60)
        chk('交作业 302', r.status_code == 302)
        hw = c.execute('SELECT * FROM homework WHERE id=?', (hid,)).fetchone()
        chk('作业变 done', hw['status'] == 'done', hw['status'])
        chk('分数回填', hw['score'] is not None, str(hw['score']))
        chk('完成时间回填', bool(hw['done_at']))
        r = st.get(BASE + '/homework', timeout=30)
        chk('老师在作业页看到', r.status_code == 200 and '闭环测试' in r.text)

        print('== 6. 老师学情工具')
        chk('条件页 200', st.get(BASE + '/teacher/cond', timeout=60).status_code == 200)
        chk('知识缺口页 200', st.get(BASE + '/teacher/gaps', timeout=60).status_code == 200)
        r = st.get(BASE + '/teacher/gaps.csv', timeout=60)
        chk('缺口 CSV', r.status_code == 200 and len(r.content) > 100, '%d 字节' % len(r.content))
        r = st.get(BASE + '/aids', timeout=60)
        chk('教辅页 200', r.status_code == 200)

    finally:
        uid = list(ids.values())
        q = ','.join('?' * len(uid)) if uid else '0'
        c.execute('DELETE FROM answers WHERE exam_id IN (SELECT id FROM exams WHERE user_id IN (%s))' % q, uid)
        c.execute('DELETE FROM exams WHERE user_id IN (%s)' % q, uid)
        c.execute('DELETE FROM paper_drafts WHERE user_id IN (%s)' % q, uid)
        c.execute('DELETE FROM homework WHERE student_id IN (%s)' % q, uid)
        c.execute('DELETE FROM plan_records WHERE plan_id IN (SELECT id FROM plans WHERE student_id IN (%s))' % q, uid)
        c.execute('DELETE FROM schedules WHERE plan_id IN (SELECT id FROM plans WHERE student_id IN (%s))' % q, uid)
        c.execute('DELETE FROM plans WHERE student_id IN (%s)' % q, uid)
        c.execute("DELETE FROM users WHERE username IN (?,?)", (T, S))
        c.commit()
        c.close()
        print('\n清理完成')
    print('\n结果：%d 通过 / %d 失败' % (ok, fail))
    sys.exit(1 if fail else 0)


if __name__ == '__main__':
    main()

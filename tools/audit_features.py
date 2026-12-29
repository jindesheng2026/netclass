# -*- coding: utf-8 -*-
"""功能面巡检：资源库检索 / 智能组卷草稿 / 专项训练 / 计算训练 / 压轴题 / 错误页 / 学情页

用法：python tools/audit_features.py [BASE]
"""
import os
import re
import sys
import time
import sqlite3

import requests
from werkzeug.security import generate_password_hash

BASE = (sys.argv[1] if len(sys.argv) > 1 else 'http://127.0.0.1:8000').rstrip('/')
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DB = os.path.join(ROOT, 'data', 'app.db')
TAG = str(int(time.time()))[-5:]
STU, TCH, PW = 'ft_s_' + TAG, 'ft_t_' + TAG, 'test1234'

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


def num_in(text, n):
    return (str(n) in text) or ('{:,}'.format(n) in text)


def cleanup():
    """按用户名前缀兜底清理（含历史残留），清理后自检"""
    c = conn()
    where = "username GLOB 'ft_s_*' OR username GLOB 'ft_t_*'"
    ids = [r['id'] for r in c.execute('SELECT id FROM users WHERE ' + where)]
    if not ids:
        c.close()
        return
    ph = ','.join('?' * len(ids))
    c.execute('DELETE FROM paper_drafts WHERE user_id IN (%s)' % ph, ids)
    for tb, col in (('homework', 'student_id'),):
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
    c.execute("DELETE FROM users WHERE username IN (?,?)", (STU, TCH))
    for un, nm, role in ((STU, '功能学员', 'student'), (TCH, '功能老师', 'teacher')):
        c.execute("""INSERT INTO users(username,password_hash,name,role,grade,subjects,created_at,approved)
                     VALUES(?,?,?,?,?,?,datetime('now','localtime'),1)""",
                  (un, generate_password_hash(PW), nm, role, '七年级', '数学'))
    c.commit()
    # 老师账号带 subjects 时，页面默认静默按第一个学科筛（临时账号 subjects=数学）
    subj_default = c.execute("SELECT subjects FROM users WHERE username=?", (TCH,)).fetchone()['subjects']
    subj_default = (subj_default or '').split(',')[0]
    total_all = c.execute("""SELECT COUNT(*) n FROM resources WHERE dup_of IS NULL
                             AND COALESCE(internal_only,0)=0
                             AND COALESCE(category,'') NOT IN ('教辅整书','讲义','课件与音视频')
                             AND (?='' OR subject=?)""", (subj_default, subj_default)).fetchone()['n']
    c.close()

    s = requests.Session()
    s.post(BASE + '/login', data={'username': STU, 'password': PW}, timeout=60)
    t = requests.Session()
    t.post(BASE + '/login', data={'username': TCH, 'password': PW}, timeout=60)

    print('1) 资源库检索')
    r = t.get(BASE + '/library', timeout=120)
    chk('老师打开资源库 200', r.status_code == 200)
    m = re.search(r'共\s*([\d,]+)', r.text)
    chk('总份数与数据库一致', bool(m) and m.group(1).replace(',', '') == str(total_all),
        '页面 %s / 库内 %d' % (m.group(1) if m else '?', total_all))
    r = t.get(BASE + '/library', params={'grade': '八年级', 'subject': '数学'}, timeout=120)
    chk('按年级学科筛选 200', r.status_code == 200)
    kw = '期中'
    r = t.get(BASE + '/library', params={'q': kw, 'grade': '八年级', 'subject': '数学'}, timeout=120)
    chk('关键词搜索 200', r.status_code == 200)
    r1 = t.get(BASE + '/library', params={'grade': '八年级', 'subject': '数学', 'page': 1}, timeout=120)
    r2 = t.get(BASE + '/library', params={'grade': '八年级', 'subject': '数学', 'page': 2}, timeout=120)
    h1 = set(re.findall(r'/paper/(\d+)', r1.text))
    h2 = set(re.findall(r'/paper/(\d+)', r2.text))
    chk('第 2 页内容不重复', not (h1 & h2), '重叠 %d 个' % len(h1 & h2))
    r = t.get(BASE + '/library', params={'page': 9999}, timeout=120)
    chk('超出页码不报错', r.status_code == 200)
    r = t.get(BASE + '/library', params={'page': 0}, timeout=60)
    chk('page=0 不报错', r.status_code == 200)
    r = s.get(BASE + '/library', params={'internal': 1}, timeout=120)
    chk('学员看不到内部卷', 'internal_only' not in r.text and r.status_code == 200)

    print('\n2) 智能组卷（草稿 → 换题 → 确认开考）')
    r = s.post(BASE + '/practice/build', data={'grade': '七年级', 'subject': '数学',
                                               'choice': 5, 'fill': 2, 'calc': 0, 'solve': 0,
                                               'difficulty': ''}, timeout=280, allow_redirects=False)
    loc = r.headers.get('Location', '')
    chk('组卷跳草稿页', r.status_code == 302 and '/practice/draft/' in loc, loc)
    did = int(re.search(r'/practice/draft/(\d+)', loc).group(1)) if '/practice/draft/' in loc else None
    if did:
        r = s.get(BASE + '/practice/draft/%d' % did, timeout=60)
        chk('草稿预览 200', r.status_code == 200)
        c = conn()
        ids = c.execute('SELECT question_ids FROM paper_drafts WHERE id=?', (did,)).fetchone()['question_ids']
        c.close()
        import json
        ids = json.loads(ids)
        chk('草稿题量 = 5+2', len(ids) == 7, '实际 %d' % len(ids))
        r = s.post(BASE + '/practice/draft/%d/swap' % did, data={'pos': 0}, timeout=120, allow_redirects=False)
        chk('换题接口可用', r.status_code == 302, str(r.status_code))
        c = conn()
        ids2 = json.loads(c.execute('SELECT question_ids FROM paper_drafts WHERE id=?', (did,)).fetchone()['question_ids'])
        c.close()
        chk('换题后题量不变', len(ids2) == len(ids), '%d -> %d' % (len(ids), len(ids2)))
        chk('换题确实换掉了', ids2[0] != ids[0], '%s -> %s' % (ids[0], ids2[0]))
        r = s.post(BASE + '/practice/draft/%d/confirm' % did, timeout=280, allow_redirects=False)
        loc = r.headers.get('Location', '')
        chk('确认后进入考试', r.status_code == 302 and '/exam/' in loc, loc)
        eid = int(re.search(r'/exam/(\d+)', loc).group(1)) if '/exam/' in loc else None
        if eid:
            chk('考试页可打开', s.get(BASE + '/exam/%d' % eid, timeout=60).status_code == 200)
            c = conn()
            chk('草稿已删除', not c.execute('SELECT 1 FROM paper_drafts WHERE id=?', (did,)).fetchone())
            c.close()

    print('\n3) 专项训练 / 计算训练 / 压轴题')
    r = s.get(BASE + '/drill', timeout=60)
    chk('专项训练页 200', r.status_code == 200)
    r = s.post(BASE + '/exam/start/drill', data={'grade': '七年级', 'subject': '数学', 'topic': '',
                                                 'n': 5}, timeout=280, allow_redirects=False)
    chk('专项训练可开考', r.status_code in (302, 200), str(r.status_code))
    drill_eid = int(re.search(r'/exam/(\d+)', r.headers.get('Location', '')).group(1)) if '/exam/' in r.headers.get('Location', '') else None
    r = s.get(BASE + '/calc', timeout=60)
    chk('计算训练页 200', r.status_code == 200)
    r = s.get(BASE + '/challenge', timeout=60)
    chk('压轴题页 200', r.status_code == 200)
    r = s.get(BASE + '/topics', timeout=60)
    chk('知识点页 200', r.status_code == 200)

    print('\n4) 错误页')
    r = t.get(BASE + '/no-such-page-xyz', timeout=60)
    chk('404 返回 404', r.status_code == 404)
    chk('404 页面友好（有返回入口）', ('返回' in r.text or '首页' in r.text or 'href="/' in r.text))
    r = s.get(BASE + '/teacher', timeout=60)
    chk('学员越权 403', r.status_code == 403)
    chk('403 页面友好', ('403' in r.text) or ('无权' in r.text) or ('返回' in r.text))

    print('\n5) 老师学情页')
    for path, name in (('/teacher/cond', '条件分布'), ('/teacher/gaps', '知识点缺口'),
                       ('/teacher/cond.csv', '条件分布CSV'), ('/teacher/gaps.csv', '缺口CSV')):
        r = t.get(BASE + path, timeout=180)
        chk('%s 可打开' % name, r.status_code == 200, str(r.status_code))

    print('\n6) 学员端页面')
    for path, name in (('/home', '学习台'), ('/mistakes', '错题本'), ('/history', '成绩单'),
                       ('/homework', '作业'), ('/account', '账号')):
        r = s.get(BASE + path, timeout=60)
        chk('%s 200' % name, r.status_code == 200, str(r.status_code))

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

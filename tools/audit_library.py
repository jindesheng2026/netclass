# -*- coding: utf-8 -*-
"""资料库搜索质量与"可开考"标注真实性抽检

用法：python tools/audit_library.py [BASE]
"""
import os
import random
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
T = 'lb_t_' + TAG
S = 'lb_s_' + TAG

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
    ids = [r['id'] for r in c.execute("SELECT id FROM users WHERE username GLOB 'lb_*'")]
    if ids:
        ph = ','.join('?' * len(ids))
        c.execute('DELETE FROM paper_drafts WHERE user_id IN (%s)' % ph, ids)
        ex = [x[0] for x in c.execute('SELECT id FROM exams WHERE user_id IN (%s)' % ph, ids)]
        for e in ex:
            c.execute('DELETE FROM answers WHERE exam_id=?', (e,))
        c.execute('DELETE FROM exams WHERE user_id IN (%s)' % ph, ids)
        c.execute('DELETE FROM users WHERE id IN (%s)' % ph, ids)
        c.commit()
    n = c.execute("SELECT COUNT(*) c FROM users WHERE username GLOB 'lb_*'").fetchone()['c']
    c.close()
    print('  清掉 %d 个测试账号，残留 %d' % (len(ids), n))


def hits(html):
    """列表里的试卷链接（/paper/<rid>），按出现顺序去重"""
    ids = re.findall(r'href="/paper/(\d+)"', html)
    out = []
    for i in ids:
        if i not in out:
            out.append(i)
    return out


def paper_titles(sess, rids, limit=3):
    out = []
    for rid in rids[:limit]:
        r = sess.get(BASE + '/paper/%s' % rid, timeout=120)
        if r.status_code != 200:
            continue
        m = re.search(r'<title>([^<]+)</title>', r.text) or re.search(r'<h1[^>]*>([^<]+)</h1>', r.text)
        out.append((rid, m.group(1).strip() if m else ''))
    return out


def main():
    c = conn()
    c.execute('DELETE FROM users WHERE username IN (?,?)', (T, S))
    c.execute("""INSERT INTO users(username,password_hash,name,role,grade,subjects,approved,created_at)
                 VALUES(?,?,?,?,?,?,1,datetime('now','localtime'))""",
              (T, generate_password_hash(PW), '库老师', 'teacher', '九年级', '数学'))
    c.execute("""INSERT INTO users(username,password_hash,name,role,grade,subjects,approved,created_at)
                 VALUES(?,?,?,?,?,?,1,datetime('now','localtime'))""",
              (S, generate_password_hash(PW), '库学员', 'student', '九年级', '数学'))
    c.commit()
    total_res = c.execute('SELECT COUNT(*) FROM resources').fetchone()[0]
    c.close()

    t = requests.Session()
    t.post(BASE + '/login', data={'username': T, 'password': PW}, timeout=60)
    s = requests.Session()
    s.post(BASE + '/login', data={'username': S, 'password': PW}, timeout=60)

    print('1) 关键词检索质量')
    for kw in ('二次函数', '反比例函数', '文言文', '电路'):
        r = t.get(BASE + '/library', params={'q': kw}, timeout=180)
        ids = hits(r.text)
        chk('「%s」有结果' % kw, len(ids) > 0, '%d 条' % len(ids))
        if ids:
            tt = paper_titles(t, ids)
            rel = sum(1 for _i, ti in tt if kw in ti)
            chk('「%s」前 %d 条标题确实含关键词' % (kw, len(tt)), rel == len(tt),
                '%d/%d，示例：%s' % (rel, len(tt), tt[0][1][:28] if tt else ''))

    print('\n2) 查不到时给友好提示')
    r = t.get(BASE + '/library', params={'q': 'zzz不存在的词组qqq'}, timeout=180)
    chk('空结果仍 200', r.status_code == 200, str(r.status_code))
    chk('给出空提示', ('没有' in r.text or '没找到' in r.text or '未找到' in r.text), '')
    chk('不报错', 'Traceback' not in r.text and r.status_code < 500, '')

    print('\n3) 年级学科筛选是否真的筛住')
    r = t.get(BASE + '/library', params={'grade': '九年级', 'subject': '数学'}, timeout=180)
    chk('筛选页 200', r.status_code == 200, str(r.status_code))
    c = conn()
    n_math9 = c.execute("""SELECT COUNT(*) FROM resources WHERE grade='九年级' AND subject='数学'
                           AND dup_of IS NULL AND answer_count>=3""").fetchone()[0]
    c.close()
    print('  库里九年级数学可开考卷 %d 张' % n_math9)
    chk('筛出结果非空', len(hits(r.text)) > 0, '%d 条' % len(hits(r.text)))

    print('\n4) 抽检 15 张"可开考"卷：标注的题数是真的吗')
    c = conn()
    rows = c.execute("""SELECT id, answer_count FROM resources
                        WHERE dup_of IS NULL AND answer_count>=3
                        AND COALESCE(internal_only,0)=0
                        ORDER BY random() LIMIT 15""").fetchall()
    ids = [x['id'] for x in rows]
    real = {r[0]: r[1] for r in c.execute(
        'SELECT resource_id, COUNT(*) FROM questions WHERE has_answer=1 '
        'AND COALESCE(opts_bad,0)=0 AND resource_id IN (%s) GROUP BY resource_id'
        % ','.join('?' * len(ids)), ids)}
    c.close()
    mismatch = [(x['id'], x['answer_count'], real.get(x['id'], 0)) for x in rows
                if x['answer_count'] != real.get(x['id'], 0)]
    chk('15 张抽样题数与库内一致', not mismatch, str(mismatch[:3]))

    opened = 0
    open_fail = []
    for x in rows[:6]:
        r = s.post(BASE + '/exam/start/paper/%d' % x['id'], timeout=40, allow_redirects=False)
        loc = r.headers.get('Location') or ''
        if r.status_code == 302 and '/exam/' in loc:
            opened += 1
        else:
            open_fail.append((x['id'], x['answer_count'], r.status_code, loc[:40]))
    chk('6 张抽样卷真的能开考', opened == 6, '%d/6 成功 %s' % (opened, open_fail[:2]))

    print('\n5) 抽检 5 张"不可开考"卷：是否真的不能开')
    c = conn()
    # 用已校准的 answer_count 抽样，别再跑逐卷相关子查询（45,036 张卷会很慢）
    few = c.execute("""SELECT id, answer_count FROM resources
                       WHERE dup_of IS NULL AND answer_count<3
                       ORDER BY random() LIMIT 5""").fetchall()
    c.close()
    refused = 0
    blocked = []
    for x in few:
        try:
            r = s.post(BASE + '/exam/start/paper/%d' % x['id'], timeout=25, allow_redirects=False)
            loc = r.headers.get('Location') or ''
            if r.status_code == 302 and '/exam/' not in loc:
                refused += 1
            else:
                blocked.append((x['id'], x['answer_count'], r.status_code, loc[:40]))
        except Exception as e:
            blocked.append((x['id'], x['answer_count'], 'TIMEOUT', type(e).__name__))
    chk('题库不足的卷开考被挡（且不卡住）', refused == len(few),
        '被挡 %d/%d %s' % (refused, len(few), blocked[:2]))

    print('\n6) 内部卷不对学员开放')
    c = conn()
    internal = c.execute("""SELECT id FROM resources WHERE internal_only=1 AND dup_of IS NULL
                            AND answer_count>=3 LIMIT 3""").fetchall()
    c.close()
    if internal:
        seen = 0
        for x in internal:
            r = s.get(BASE + '/library', params={'q': str(x['id'])}, timeout=180)
            if '/paper/%d"' % x['id'] not in r.text:
                seen += 1
        chk('学员检索不到内部卷', seen == len(internal), '%d/%d 隐藏' % (seen, len(internal)))
    else:
        print('  （库里没有标注内部卷，跳过）')

    print('\n7) 资源库规模口径')
    r = t.get(BASE + '/library', timeout=180)
    m = re.search(r'共\s*([\d,]+)\s*(?:份|条|个)', r.text)
    shown = int(m.group(1).replace(',', '')) if m else -1
    c = conn()
    # 页面默认口径：去重 + 非内部 + 排除教辅/讲义/课件 + 老师默认学科（数学）
    n_page = c.execute("""SELECT COUNT(*) FROM resources WHERE dup_of IS NULL
                          AND COALESCE(internal_only,0)=0 AND subject='数学'
                          AND COALESCE(category,'') NOT IN ('教辅整书','讲义','课件与音视频')""").fetchone()[0]
    c.close()
    chk('列表总数与页面口径一致', shown == n_page, '页面 %s / 库里 %d' % (shown, n_page))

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

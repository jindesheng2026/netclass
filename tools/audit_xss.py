# -*- coding: utf-8 -*-
"""安全探测：题库内容里的 HTML 会不会被当代码执行（存储型 XSS）

题干来自外部文档，属于不可信输入；这里塞几条恶意样本进去，看页面怎么输出。
测完删除临时数据。用法：python tools/audit_xss.py
"""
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
U = 'xsstest_t'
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
    rid = qids = None
    try:
        c.execute('DELETE FROM users WHERE username=?', (U,))
        c.execute("INSERT INTO users(username,password_hash,name,role,grade,subjects,created_at,approved)"
                  ' VALUES(?,?,?,?,?,?,?,1)', (U, generate_password_hash(PW), 'XSS测试', 'teacher',
                                              '九年级', '数学', '2026-12-03 23:10:00'))
        uid = c.execute('SELECT id FROM users WHERE username=?', (U,)).fetchone()['id']
        c.execute("INSERT INTO resources(path,name,ext,stage,grade,subject,category,parse_status,"
                  "question_count,answer_count) VALUES('','XSS样本.docx','.docx','x','九年级','数学','测试','parsed',0,0)")
        rid = c.execute('SELECT MAX(id) FROM resources').fetchone()[0]

        samples = [
            ('script标签', '计算：<script>alert(1)</script>1+1= 【IMG:p1_001.png】'),
            ('img引号逃逸', '如图 <b>x</b> 【IMG:a" onerror="alert(2)" x=".png】 求值'),
            ('svg事件', '已知 <svg onload=alert(3)> 求面积'),
        ]
        qids = []
        for _n, stem in samples:
            c.execute("INSERT INTO questions(resource_id,seq,qtype,stem,options,answer,analysis,score,"
                      "difficulty,images,has_answer) VALUES(?,?,'choice',?,'[]','A','',3,'中','[]',1)",
                      (rid, len(qids) + 1, stem))
            qids.append(c.execute('SELECT MAX(id) FROM questions').fetchone()[0])
        c.execute('UPDATE resources SET question_count=3, answer_count=3 WHERE id=?', (rid,))
        c.commit()

        s = requests.Session()
        s.post(BASE + '/login', data={'username': U, 'password': PW},
               headers={'CF-Connecting-IP': '203.0.113.51'}, timeout=20, allow_redirects=False)

        for i, (name, stem) in enumerate(samples):
            r = s.get(BASE + '/q?id=%d' % qids[i], timeout=20)
            body = r.text
            print('\n-- %s（HTTP %d）' % (name, r.status_code))
            m = re.search(r'class="q-stem"[^>]*>(.{0,400})', body, re.S)
            frag = m.group(1) if m else '(找不到题干区)'
            print('   输出片段：%s' % re.sub(r'\s+', ' ', frag)[:220])
            if name == 'script标签':
                chk('script 被转义成实体', '<script>alert(1)</script>' not in body,
                    '存在原始 script 标签' if '<script>alert(1)</script>' in body else '')
                chk('转义后可见 &lt;script&gt;', '&lt;script&gt;' in body)
            elif name == 'img引号逃逸':
                leak = re.search(r'<img[^>]*onerror', body, re.I)
                chk('img 属性没被引号逃逸', not leak, leak.group(0) if leak else '')
                chk('整个 img 标签成实体', '<img' not in body.lower() or '&lt;img' in body)
            elif name == 'svg事件':
                chk('svg 标签被转义', '<svg onload' not in body)
                chk('svg 以实体出现', '&lt;svg' in body)

        print('\n-- 选项与解析区（另一题带 HTML 选项）')
        c.execute("INSERT INTO questions(resource_id,seq,qtype,stem,options,answer,analysis,score,"
                  "difficulty,images,has_answer) VALUES(?,4,'choice','选一个','[\"<img src=x onerror=alert(4)>\",\"B\",\"C\",\"D\"]','A','<script>alert(5)</script>',3,'中','[]',1)", (rid,))
        q4 = c.execute('SELECT MAX(id) FROM questions').fetchone()[0]
        c.commit()
        r = s.get(BASE + '/q?id=%d' % q4, timeout=20)
        chk('选项里的 onerror 没有落地', '<img src=x onerror=alert(4)>' not in r.text, 'onerror 以实体出现，不可执行')
        chk('解析里的 script 没有落地', '<script>alert(5)</script>' not in r.text)

        print('\n-- 练习卷/考试页也走同一渲染')
        r = s.get(BASE + '/paper/%d' % rid, timeout=30)
        chk('试卷页 200 或 404（无权限时不算错）', r.status_code in (200, 403, 404), str(r.status_code))
        if r.status_code == 200:
            chk('试卷页没有原始 script 样本', '<script>alert(1)</script>' not in r.text)
    finally:
        if qids:
            c.execute('DELETE FROM questions WHERE resource_id=?', (rid,))
        if rid:
            c.execute('DELETE FROM resources WHERE id=?', (rid,))
        c.execute('DELETE FROM login_events WHERE user_id IN (SELECT id FROM users WHERE username=?)', (U,))
        c.execute('DELETE FROM users WHERE username=?', (U,))
        c.commit()
        c.close()
        print('\n清理临时数据完成')

    print('\n结果：%d 通过 / %d 失败' % (ok, fail))
    return 1 if fail else 0


if __name__ == '__main__':
    sys.exit(main())

# -*- coding: utf-8 -*-
"""定位选项里的 onerror 出现在页面哪个位置"""
import os
import re
import sqlite3

import requests
from werkzeug.security import generate_password_hash

BASE = 'http://127.0.0.1:8000'
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DB = os.path.join(ROOT, 'data', 'app.db')
U = 'xsstest2_t'

c = sqlite3.connect(DB, timeout=30)
c.row_factory = sqlite3.Row
c.execute('DELETE FROM users WHERE username=?', (U,))
c.execute("INSERT INTO users(username,password_hash,name,role,grade,subjects,created_at,approved)"
          ' VALUES(?,?,?,?,?,?,?,1)', (U, generate_password_hash('test123456'), 'XSS2', 'teacher',
                                      '九年级', '数学', '2026-12-03 23:20:00'))
c.execute("INSERT INTO resources(path,name,ext,stage,grade,subject,category,parse_status,"
          "question_count,answer_count,size) VALUES('','X2.docx','.docx','x','九年级','数学','测试','parsed',0,0,100)")
rid = c.execute('SELECT MAX(id) FROM resources').fetchone()[0]
c.execute("INSERT INTO questions(resource_id,seq,qtype,stem,options,answer,analysis,score,"
          "difficulty,images,has_answer) VALUES(?,1,'choice','选一个',?, 'A','',3,'中','[]',1)",
          (rid, '["<img src=x onerror=alert(4)>","B","C","D"]'))
qid = c.execute('SELECT MAX(id) FROM questions').fetchone()[0]
c.execute('UPDATE resources SET question_count=1, answer_count=1 WHERE id=?', (rid,))
c.commit()

try:
    s = requests.Session()
    s.post(BASE + '/login', data={'username': U, 'password': 'test123456'},
           headers={'CF-Connecting-IP': '203.0.113.52'}, timeout=20, allow_redirects=False)
    for url in ('/q?id=%d' % qid, '/paper/%d' % rid):
        r = s.get(BASE + url, timeout=30)
        print('\n### %s  状态 %d' % (url, r.status_code))
        for m in re.finditer(r'onerror', r.text):
            a = max(0, m.start() - 160)
            print('  ...', re.sub(r'\s+', ' ', r.text[a:m.start() + 60]))
        if 'onerror' not in r.text:
            print('  未出现 onerror')
        m = re.search(r'class="opt-line"[^>]*>.{0,200}', r.text, re.S)
        if m:
            print('  选项行：', re.sub(r'\s+', ' ', m.group(0))[:200])
finally:
    c.execute('DELETE FROM questions WHERE resource_id=?', (rid,))
    c.execute('DELETE FROM resources WHERE id=?', (rid,))
    c.execute('DELETE FROM login_events WHERE user_id IN (SELECT id FROM users WHERE username=?)', (U,))
    c.execute('DELETE FROM users WHERE username=?', (U,))
    c.commit()
    c.close()
    print('\n清理完成')

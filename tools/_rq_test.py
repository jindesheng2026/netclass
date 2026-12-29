# -*- coding: utf-8 -*-
"""端到端验证「待复核 → 一键报错 → 报错目录」"""
import sqlite3, urllib.request, urllib.parse, http.cookiejar, re

BASE = 'http://127.0.0.1:8000'
cj = http.cookiejar.CookieJar()
op = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(cj))

# 1) 取一个可疑题
c = sqlite3.connect(r'E:\jin\netclass\data\app.db')
qid = c.execute("SELECT qid FROM quality_flags WHERE active=1 AND flag IN "
                "('stem_next_q','empty_stem','relic_stem','img_missing') LIMIT 1").fetchone()[0]
print('取可疑题 #%d' % qid)

# 2) 登录
data = urllib.parse.urlencode({'username': 'teacher', 'password': 'teacher123'}).encode()
op.open(BASE + '/login', data).read()

# 3) 单题页是否挂上灰标
html = op.open(BASE + '/q/%d' % qid).read().decode('utf-8', 'ignore')
print('单题页含待复核标：', 'rq-tag' in html and 'data-qid="%d"' % qid in html)

# 4) 提交报错
data = urllib.parse.urlencode({'qid': qid, 'kind': 'stem', 'note': '自动化验证：题干有截断'}).encode()
r = op.open(BASE + '/api/qreport', data).read().decode('utf-8', 'ignore')
print('提交返回：', r)

# 5) 报错目录里查
html = op.open(BASE + '/qc').read().decode('utf-8', 'ignore')
print('/qc 含报错目录：', '报错目录' in html, '｜含本题：', '#%d' % qid in html)

n = c.execute("SELECT COUNT(*), MAX(id) FROM q_report").fetchone()
print('库内 q_report：%d 条，最大 id=%s' % n)
# 撤掉验证数据，避免污染目录
c.execute("DELETE FROM q_report WHERE note LIKE '自动化验证%'")
c.commit()
print('已清验证记录，剩 %d 条' % c.execute("SELECT COUNT(*) FROM q_report").fetchone()[0])
c.close()

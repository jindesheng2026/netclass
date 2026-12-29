# -*- coding: utf-8 -*-
import sys, re, json, sqlite3
sys.stdout.reconfigure(encoding="utf-8")
import requests
B = "http://127.0.0.1:8000"
s = requests.Session()
s.post(B + "/login", data={"username": "web_t", "password": "zhycsz59"}, allow_redirects=True, timeout=20)

# 1) 默认不改 → 应严格按深圳中考化学 14 题 45 分
data = {"grade": "九年级", "subject": "化学", "edition": "", "term": "", "ptype": "whole",
        "title": "PY默认结构测试", "difficulty": "", "layout": "exam",
        "choice": "10", "fill": "0", "calc": "0", "solve": "4"}
r = s.post(B + "/practice/build", data=data, allow_redirects=True, timeout=60)
print("默认提交:", r.status_code, r.url)
c = sqlite3.connect(r"E:\jin\netclass\data\app.db"); c.row_factory = sqlite3.Row
d = c.execute("SELECT * FROM paper_drafts WHERE title LIKE 'PY默认结构测试%' ORDER BY id DESC LIMIT 1").fetchone()
if d:
    cfg = json.loads(d['config']); ids = json.loads(d['question_ids'])
    print("  草稿", d['id'], "| layout", cfg.get('layout'), "custom", cfg.get('custom'),
          "| 题", len(ids), "| 总分", round(sum(cfg.get('scores') or []), 1))
    qs = c.execute("SELECT id,qtype,sub FROM questions WHERE id IN (%s)" % ",".join("?"*len(ids)), ids).fetchall()
    m = {q['id']: q for q in qs}
    print("  题型序列:", [(m[i]['qtype'], m[i]['sub'] or '-') for i in ids if i in m])

# 2) 草稿页能打开吗
did = d['id'] if d else None
if did:
    rp = s.get(B + "/practice/draft/%d" % did, timeout=30)
    print("草稿页:", rp.status_code, "长度", len(rp.text), "| 含自定义提示:", "自定义" in rp.text)

# 3) 清理两张测试草稿
n = c.execute("DELETE FROM paper_drafts WHERE title LIKE 'PY自定义题量测试%' OR title LIKE 'PY默认结构测试%'").rowcount
c.commit()
print("清理测试草稿:", n)

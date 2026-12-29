# -*- coding: utf-8 -*-
import sys, re, json, sqlite3
sys.stdout.reconfigure(encoding="utf-8")
import requests
B = "http://127.0.0.1:8000"
s = requests.Session()
r = s.post(B + "/login", data={"username": "web_t", "password": "zhycsz59"}, allow_redirects=True, timeout=20)
print("登录:", r.status_code, r.url)

r = s.get(B + "/practice/build", params={"grade": "九年级", "subject": "化学"}, timeout=20)
h = r.text
print("组卷页:", r.status_code, "长度", len(h))
print("  仍 readOnly 写死:", "readOnly = true" in h)
print("  自定义提示:", "下面的题量可以直接改" in h)
m = re.search(r'const KSCORE = (\{[^}]*\})', h); print("  KSCORE:", m.group(1) if m else "缺")
vals = re.findall(r'name="(choice|fill|calc|solve)"[^>]*value="(\d+)"', h)
print("  默认题量:", vals)

# 提交自定义：化学默认 选10/填0/算0/解4 → 改成 选8/解3（科普1 实验1 工艺1 混合）
data = {"grade": "九年级", "subject": "化学", "edition": "", "term": "", "ptype": "whole",
        "title": "PY自定义题量测试", "difficulty": "", "layout": "exam",
        "choice": "8", "fill": "0", "calc": "0", "solve": "3"}
r2 = s.post(B + "/practice/build", data=data, allow_redirects=True, timeout=60)
print("提交:", r2.status_code, r2.url)

c = sqlite3.connect(r"E:\jin\netclass\data\app.db"); c.row_factory = sqlite3.Row
d = c.execute("SELECT * FROM paper_drafts WHERE title LIKE 'PY自定义题量测试%' ORDER BY id DESC LIMIT 1").fetchone()
if d:
    cfg = json.loads(d['config']); ids = json.loads(d['question_ids'])
    print("草稿:", d['id'], "|", d['title'])
    print("  layout:", cfg.get('layout'), "custom:", cfg.get('custom'), "spec:", cfg.get('spec'))
    print("  target_total:", cfg.get('target_total'), " 题数:", len(ids), " scores:", cfg.get('scores'))
    print("  合计分:", round(sum(cfg.get('scores') or []), 1))
else:
    print("没找到草稿；页面提示:", re.findall(r'class="flash[^"]*"[^>]*>([^<]+)', r2.text)[:3])


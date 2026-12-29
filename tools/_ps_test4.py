# -*- coding: utf-8 -*-
import sys, re, json, requests, sqlite3
sys.stdout.reconfigure(encoding="utf-8")
s = requests.Session()
s.post("http://127.0.0.1:8000/login", data={"username":"web_t","password":"zhycsz59"})
for q in ["grade=高中&subject=数学", "grade=初中&subject=语文", "grade=初中&subject=数学"]:
    r = s.get("http://127.0.0.1:8000/practice/build?" + q)
    opts = re.findall(r'<option value="(exam|free)"[^>]*>([^<]*)</option>', r.text)
    print(q, r.status_code, opts)
# 自由配题仍能出卷
r = s.post("http://127.0.0.1:8000/practice/build", data={"grade":"初中","subject":"语文","layout":"free","ptype":"whole","choice":"6","fill":"4","calc":"0","solve":"2","term":"","edition":"","difficulty":"","title":""}, allow_redirects=True)
m = re.search(r'/practice/draft/(\d+)', r.url)
print("free build", r.status_code, r.url)
did = int(m.group(1)) if m else None
if did:
    p = s.get("http://127.0.0.1:8000/practice/draft/%d" % did)
    print("  preview 满分", re.search(r'满分 ([\d.]+)', p.text).group(1), "卷型字段", "卷型：" in p.text)
# 清理测试数据
c = sqlite3.connect(r"E:\jin\netclass\data\app.db")
c.execute("delete from answers where exam_id in (651,652)")
c.execute("delete from exams where id in (651,652)")
c.execute("delete from paper_drafts where id in (664,665,666%s)" % ((",%d" % did) if did else ""))
c.commit()
print("剩余测试卷", c.execute("select count(*) from exams where id in (651,652)").fetchone()[0],
      "剩余测试草稿", c.execute("select count(*) from paper_drafts where id in (664,665,666)").fetchone()[0])
print("q_scores 列", [r[1] for r in c.execute("PRAGMA table_info(exams)")][-1])

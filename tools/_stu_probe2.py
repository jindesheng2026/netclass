# -*- coding: utf-8 -*-
import sys, re, json, requests, sqlite3
sys.stdout.reconfigure(encoding="utf-8")
B = "http://127.0.0.1:8000"
c = sqlite3.connect(r"E:\jin\netclass\data\app.db")
UN = "stu_probe_x1"
uid = c.execute("select id from users where username=?", (UN,)).fetchone()[0]
s = requests.Session(); s.post(B + "/login", data={"username": UN, "password": "probe123456"})
# 八年级按自由配题组卷
r = s.post(B + "/practice/build", data={"grade": "八年级", "subject": "数学", "layout": "free", "ptype": "whole",
                                        "choice": "8", "fill": "4", "calc": "0", "solve": "4",
                                        "term": "", "edition": "", "difficulty": "", "title": ""}, allow_redirects=True)
m = re.search(r'/practice/draft/(\d+)', r.url)
print("组卷", r.status_code, r.url if not m else "did=%s" % m.group(1))
did = int(m.group(1))
p = s.get(B + "/practice/draft/%d" % did)
print("预览", p.status_code, "满分", re.search(r'满分 ([\d.]+)', p.text).group(1), "题数", len(set(re.findall(r'第 (\d+) 题', p.text))))
# 换第 2 题
r2 = s.post(B + "/practice/draft/%d/swap" % did, data={"pos": "1"}, allow_redirects=True)
print("换题", r2.status_code, "提示换题" in r2.text or "已换" in r2.text)
r = s.post(B + "/practice/draft/%d/confirm" % did, allow_redirects=True)
eid = int(re.search(r'/exam/(\d+)', r.url).group(1))
print("开考 eid", eid, "满分", re.search(r'满分 ([\d.]+)', r.text).group(1))
ids = json.loads(c.execute("select question_ids from exams where id=?", (eid,)).fetchone()[0])
ans = {}
for qid in ids[:8]:
    row = c.execute("select qtype, answer, options from questions where id=?", (qid,)).fetchone()
    if row and row[0] in ("choice", "multi") and row[1]:
        ans[str(qid)] = str(row[1]).strip()[:1]
rr = s.post(B + "/api/exam/%d/save" % eid, json={"answers": ans})
print("保存", rr.status_code, rr.text.strip()[:60])
rr = s.post(B + "/exam/%d/submit" % eid, json={"answers": ans}, allow_redirects=True)
print("交卷", rr.status_code, rr.url)
score = c.execute("select score, total_score, auto_score, pending_score, status from exams where id=?", (eid,)).fetchone()
print("库内成绩", score)
rr = s.get(B + "/result/%d" % eid); print("结果页", rr.status_code, len(rr.content))
rr = s.get(B + "/mistakes"); print("错题本", rr.status_code, "有错题" if "错题" in rr.text else "?")
rr = s.get(B + "/history"); print("成绩单", rr.status_code, "已完成" in rr.text)
# 待审核权限（先把 approved 置 0 再看导出）
c.execute("update users set approved=0 where id=?", (uid,)); c.commit()
rr = s.post(B + "/export/exam/%d" % eid, allow_redirects=True)
print("未开通导出", rr.status_code, "开通" in rr.text or "审核" in rr.text)
rm = s.post(B + "/practice/build", data={"grade": "八年级", "subject": "数学", "layout": "free", "ptype": "whole",
                                         "choice": "3", "fill": "0", "calc": "0", "solve": "0", "term": "", "edition": "", "difficulty": "", "title": ""}, allow_redirects=True)
print("未开通组卷", rm.status_code, re.search(r'/practice/draft/(\d+)', rm.url).group(1) if re.search(r'/practice/draft/(\d+)', rm.url) else "被挡/回退")
print("EID", eid, "UID", uid)

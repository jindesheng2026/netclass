# -*- coding: utf-8 -*-
import sys, re, json, requests, sqlite3
sys.stdout.reconfigure(encoding="utf-8")
S = requests.Session()
S.post("http://127.0.0.1:8000/login", data={"username":"web_t","password":"zhycsz59"})
r = S.post("http://127.0.0.1:8000/practice/build",
           data={"grade":"九年级","subject":"化学","ptype":"whole","layout":"exam",
                 "edition":"","term":"","unit":"1"}, allow_redirects=True)
t = re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", r.text))
print("九年级化学组卷:", r.status_code, r.url)
print("概要:", re.findall(r"(\d+) 题[^0-9]{0,6}满分 (\d+(?:\.\d+)?) 分", t)[:1], "差:", re.findall(r"差 \d+ 道", t)[:4])
did = int(r.url.rstrip("/").split("/")[-1])
c = sqlite3.connect(r"E:\jin\netclass\data\app.db"); c.row_factory = sqlite3.Row
ids = json.loads(c.execute("SELECT question_ids FROM paper_drafts WHERE id=?", (did,)).fetchone()[0])
for i, qid in enumerate(ids, 1):
    q = c.execute("SELECT qtype, sub, stem FROM questions WHERE id=?", (qid,)).fetchone()
    if i > 10:
        print(f"  {i}. {q['qtype']} {q['sub']}  {(q['stem'] or '')[:52]}".replace("\n", " "))
print("草稿", did, "（测试用，随后删除）")
c.execute("DELETE FROM paper_drafts WHERE id=?", (did,)); c.commit()

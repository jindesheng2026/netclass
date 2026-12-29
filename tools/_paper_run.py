# -*- coding: utf-8 -*-
import sys, re, requests
sys.path.insert(0, r"E:\jin\netclass")
sys.stdout.reconfigure(encoding="utf-8")
S = requests.Session()
S.post("http://127.0.0.1:8000/login", data={"username":"web_t","password":"zhycsz59"})
for subj in ("数学","化学","物理"):
    r = S.post("http://127.0.0.1:8000/practice/build",
               data={"grade":"初中","subject":subj,"ptype":"whole","layout":"exam",
                     "edition":"","term":"","unit":"1"},
               allow_redirects=True)
    t = re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", r.text))
    m = re.findall(r"(\d+) 题[^0-9]{0,6}满分 (\d+(?:\.\d+)?) 分", t)
    money = re.findall(r"满分 (\d+(?:\.\d+)?) 分", t)[:2]
    diff = re.findall(r"差 (\d+(?:\.\d+)?) 分", t)
    print(subj, r.status_code, "题数/满分:", m[:2], "满分文本:", money, "差额:", diff[:2])
    print("   ", re.findall(r"卷型：[^｜<]{0,40}", t)[:1])

# -*- coding: utf-8 -*-
import sys, re, requests
sys.stdout.reconfigure(encoding="utf-8")
S = requests.Session()
S.post("http://127.0.0.1:8000/login", data={"username":"web_t","password":"zhycsz59"})
for g in ("九年级", "初中"):
    r = S.get("http://127.0.0.1:8000/practice/build", params={"grade": g, "subject": "化学"})
    t = r.text
    print(g, "化学 出题结构:", re.findall(r'<option value="exam"[^>]*>([^<]+)</option>', t) or "无（自由配题）")
    print("   quota:", re.findall(r'name="(\w+)" min="0" max="20" value="(\d+)"', t))
for g in ("九年级", "八年级"):
    r = S.get("http://127.0.0.1:8000/practice/build", params={"grade": g, "subject": "物理"})
    print(g, "物理 结构:", re.findall(r'<option value="exam"[^>]*>([^<]+)</option>', r.text) or "无")
r = S.get("http://127.0.0.1:8000/practice/build")
print("默认页(九年级数学):", re.findall(r'<option value="exam"[^>]*>([^<]+)</option>', r.text) or "无")

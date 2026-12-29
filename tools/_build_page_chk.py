# -*- coding: utf-8 -*-
import sys, re, requests
sys.stdout.reconfigure(encoding="utf-8")
S = requests.Session()
S.post("http://127.0.0.1:8000/login", data={"username":"web_t","password":"zhycsz59"})
r = S.get("http://127.0.0.1:8000/practice/build")
t = r.text
print("默认页 状态", r.status_code)
print("默认科目 selected:", re.findall(r'<option value="([^"]+)" selected>', t)[:6])
print("出题结构 options:", re.findall(r'<option value="exam"[^>]*>([^<]+)</option>', t))
print("解答题标题:", re.findall(r'data-k="solve">([^<]+)<', t))
print("说明:", re.findall(r'line-height:1.55">([^<]+)<', t)[:1])
print("quota 输入:", re.findall(r'name="(\w+)" min="0" max="20" value="(\d+)"', t))
r2 = S.get("http://127.0.0.1:8000/practice/build?grade=%E5%88%9D%E4%B8%AD&subject=%E5%8C%96%E5%AD%A6")
t2 = r2.text
print("\n化学页 出题结构:", re.findall(r'<option value="exam"[^>]*>([^<]+)</option>', t2))
print("化学页 解答题标题:", re.findall(r'data-k="solve">([^<]+)<', t2))
print("化学页 quota:", re.findall(r'name="(\w+)" min="0" max="20" value="(\d+)"', t2))
print("化学页 note:", re.findall(r'line-height:1.55">([^<]+)<', t2)[:1])

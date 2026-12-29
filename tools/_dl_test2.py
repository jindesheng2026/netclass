# -*- coding: utf-8 -*-
import sys, requests, re, sqlite3
sys.stdout.reconfigure(encoding="utf-8")
B = "http://127.0.0.1:8000"
def sess(u,p):
    s = requests.Session(); s.post(B+"/login", data={"username":u,"password":p}); return s
t = sess("web_t","zhycsz59")
h = t.get(B+"/paper/738828").text
print("老师页面按钮: 下载", "下载/打印原卷" in h, "| 导出", "导出 Word" in h, "| 重新解析", "重新解析" in h)
s1 = sess("huanghaoran","123456")
h1 = s1.get(B+"/paper/738828").text
print("已审核学员: 下载按钮", "下载/打印原卷" in h1, "| 重新解析", "重新解析" in h1,
      "| GET下载", s1.get(B+"/download/738828").status_code,
      "| POST解析", s1.post(B+"/paper/738828/parse").status_code)
print("老师 POST解析(force=0,不重建):", t.post(B+"/paper/738828/parse").status_code)

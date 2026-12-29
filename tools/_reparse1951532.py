# -*- coding: utf-8 -*-
import sys, os
sys.path.insert(0, r"E:\jin\netclass")
import parser
pdf = r"E:\BaiduNetdiskDownload\初中整理266\八年级\八年级上册\八上数学\浙教版\【浙教】八上数学一课一练-新版\3.1 认识不等式（分层练习）.pdf"
res = {"id": 999999, "path": pdf, "subject": "数学", "unit": "3.1 认识不等式"}
st, qs, msg = parser.parse_resource(res)[:3]
print("status", st, "msg", msg, "题数", len(qs))
for q in qs:
    print("=== seq", q.get("seq"), "type", q.get("qtype"))
    print("STEM:", repr((q.get("stem") or "")[:260]))

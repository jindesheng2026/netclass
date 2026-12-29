# -*- coding: utf-8 -*-
import pymupdf
p = r"E:\BaiduNetdiskDownload\初中整理266\八年级\八年级上册\八上数学\苏科版\【苏科】八上数学一课一练-新版\2.3.1 无理数（分层练习）.pdf"
doc = pymupdf.open(p)
for i in range(doc.page_count):
    t = doc[i].get_text()
    if "最小的是" in t:
        idx = t.find("最小的是")
        print("=== page", i + 1, " context:")
        print(repr(t[max(0, idx - 120):idx + 60]))
        # 打印该题附近的字符码位
        seg = t[max(0, idx - 120):idx]
        print([(ch, hex(ord(ch))) for ch in seg if ord(ch) > 0x2400 or ord(ch) < 0x20])
        break

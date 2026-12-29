# -*- coding: utf-8 -*-
import sys, re, requests
sys.stdout.reconfigure(encoding="utf-8")
S = requests.Session()
S.post("http://127.0.0.1:8000/login", data={"username":"web_t","password":"zhycsz59"})
for qs in ("?kw=摩擦力&sub=作图", "?kw=摩擦力&subject=物理&sub=实验", "?kw=欧姆定律&sub=作图", "?kw=压强"):
    r = S.get("http://127.0.0.1:8000/search" + qs)
    t = re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", r.text))
    m = re.findall(r"命中 ([\d,]+) 道[^ ]* · 第 (\d+)/(\d+) 页 · ([\d.]+) 秒", t)
    labs = re.findall(r"解答题·\S+", t)
    print(qs, r.status_code, m[:1], "IMG残留:", r.text.count("【IMG"), set(labs))

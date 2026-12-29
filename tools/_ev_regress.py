# -*- coding: utf-8 -*-
"""D201 回归（真实路由）：页面 + 组卷抽题 + 讲义卷浏览。"""
import sys

sys.stdout.reconfigure(encoding="utf-8")
sys.path.insert(0, r"E:\jin\netclass")
from app import app  # noqa

app.config["TESTING"] = True
PATHS = ["/home", "/library", "/library?status=failed", "/search", "/teacher", "/teacher/review",
         "/practice/build", "/drill", "/challenge", "/topics", "/calc", "/plans", "/homework",
         "/paper/734015", "/paper/731459", "/paper/13", "/paper/51561", "/aids", "/mistakes", "/history"]
ok = bad = 0
for p in PATHS:
    c = app.test_client()
    c.post("/login", data={"username": "web_t", "password": "zhycsz59"})
    r = c.get(p)
    if r.status_code == 200:
        ok += 1
        print("OK %-26s %d bytes" % (p, len(r.data)))
    else:
        bad += 1
        print("!! %-26s %s" % (p, r.status_code))
print("\n页面 %d：%d 正常 / %d 异常" % (len(PATHS), ok, bad))

c = app.test_client()
c.post("/login", data={"username": "web_t", "password": "zhycsz59"})
r = c.post("/practice/build", data={"grade": "九年级", "subject": "数学", "n_choice": "6",
                                    "n_blank": "2", "n_solve": "2", "n_judge": "0", "n_multi": "0"})
loc = r.headers.get("Location") or ""
print("\n组卷 6+2+2：", r.status_code, loc[:70])
if loc.startswith("/practice/draft/"):
    r2 = c.get(loc)
    txt = r2.data.decode("utf-8", "ignore")
    import re
    m = re.search(r"共\s*(\d+)\s*题", txt)
    print("  预览页", r2.status_code, "题数标记:", m.group(0) if m else "未见")

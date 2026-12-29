# -*- coding: utf-8 -*-
import sys, os
sys.path.insert(0, r"E:\jin\netclass"); os.chdir(r"E:\jin\netclass")
import app, mathfmt
tests = [
    "解法一：所列出的方程为 (650)/(2x-3) = (400)/(x) ；",
    "解法二：所列出的方程为 (650)/(x) = 2×(400)/(x) - 3 ．",
    "依题意得：(650)/(2x-3) = (400)/(x) ，",
    "(650)/(x) = 2×(400)/(x) - 3 ，",
]
with app.app.test_request_context("/"):
    for t in tests:
        print("IN :", t)
        print("OUT:", str(app.render_q(t, 737940, opt=False)))
        print()

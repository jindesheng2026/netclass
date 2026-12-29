# -*- coding: utf-8 -*-
"""截图 /q/1700868 与 /q/1752126"""
import os
import sys

from playwright.sync_api import sync_playwright

os.chdir(r"E:\jin\netclass")
with sync_playwright() as p:
    b = p.chromium.launch()
    pg = b.new_page(viewport={'width': 1100, 'height': 1400})
    for qid in (1700868, 1752126):
        pg.goto('http://127.0.0.1:8000/login')
        pg.fill('input[name=username]', 'teacher')
        pg.fill('input[name=password]', 'teacher')
        pg.click('button[type=submit]')
        pg.wait_for_timeout(600)
        pg.goto('http://127.0.0.1:8000/q/%d' % qid)
        pg.wait_for_timeout(400)
        out = r'E:\jin\netclass\data\export\_d440_shot_%d.png' % qid
        pg.screenshot(path=out, full_page=False)
        print('saved', out, pg.title())
    b.close()

# -*- coding: utf-8 -*-
"""移动端适配巡检：390 / 768 两个宽度遍历核心页面，查横向溢出并截图

用法：python tools/audit_mobile.py
"""
import os
import sys
import time
import sqlite3

from playwright.sync_api import sync_playwright
from werkzeug.security import generate_password_hash

BASE = 'http://127.0.0.1:8000'
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DB = os.path.join(ROOT, 'data', 'app.db')
OUT = os.path.join(ROOT, 'data', 'export')
TAG = 'mob' + str(int(time.time()))[-5:]
TCH, STU, PW = 't_' + TAG, 's_' + TAG, 'test1234'

PAGES_T = [
    ('老师首页', '/teacher'),
    ('账号审核', '/teacher/users'),
    ('发码页', '/teacher/codes'),
    ('培训计划', '/plans'),
    ('资料库', '/library'),
]
PAGES_S = [
    ('学习台', '/home'),
    ('资料库', '/library'),
    ('我的课', '/myplan'),
    ('成绩单', '/history'),
    ('错题本', '/wrong'),
    ('输码页', '/redeem'),
]


def seed():
    c = sqlite3.connect(DB)
    c.execute("DELETE FROM users WHERE username IN (?,?)", (TCH, STU))
    c.execute("""INSERT INTO users(username,password_hash,name,role,grade,subjects,created_at,approved)
                 VALUES(?,?,?,?,?,?,datetime('now','localtime'),1)""",
              (TCH, generate_password_hash(PW), '手机老师', 'teacher', '', ''))
    c.execute("""INSERT INTO users(username,password_hash,name,role,grade,subjects,created_at,approved)
                 VALUES(?,?,?,?,?,?,datetime('now','localtime'),1)""",
              (STU, generate_password_hash(PW), '手机学员', 'student', '七年级', '数学'))
    c.commit()
    c.close()


def clean():
    c = sqlite3.connect(DB)
    c.execute("DELETE FROM users WHERE username IN (?,?)", (TCH, STU))
    c.commit()
    c.close()


def main():
    seed()
    bad = []
    with sync_playwright() as p:
        br = p.chromium.launch()
        for w, h in ((390, 844), (768, 1024)):
            tag = 'm%d' % w
            for role, pages, user in (('t', PAGES_T, TCH), ('s', PAGES_S, STU)):
                ctx = br.new_context(viewport={'width': w, 'height': h}, device_scale_factor=1)
                pg = ctx.new_page()
                pg.goto(BASE + '/login')
                pg.fill('input[name=username]', user)
                pg.fill('input[name=password]', PW)
                pg.click('button[type=submit]')
                pg.wait_for_load_state('networkidle')
                for name, path in pages:
                    pg.goto(BASE + path)
                    pg.wait_for_load_state('networkidle')
                    sw = pg.evaluate('Math.max(document.documentElement.scrollWidth, document.body.scrollWidth)')
                    over = sw - w
                    flag = '溢出 %dpx' % over if over > 2 else 'ok'
                    print('  %s %s %-8s 宽%d scrollWidth=%d  %s' % (role, tag, name, w, sw, flag))
                    if over > 2:
                        bad.append('%s %s 宽%d 溢出%dpx' % (role, name, w, over))
                        pg.screenshot(path=os.path.join(OUT, '_mob_%s_%s_%d.png' % (role, name, w)), full_page=True)
                ctx.close()
        br.close()
    clean()
    print('\n溢出问题 %d 个' % len(bad))
    for b in bad:
        print('  ·', b)
    return 0 if not bad else 1


if __name__ == '__main__':
    sys.exit(main())

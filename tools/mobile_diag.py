# -*- coding: utf-8 -*-
"""找出手机视口下超宽（导致横向溢出）的元素"""
import sys
from playwright.sync_api import sync_playwright

BASE = 'http://127.0.0.1:8000'
paths = sys.argv[1:] or ['/home', '/history']

JS = """() => {
  const W = document.documentElement.clientWidth;
  const out = [];
  document.querySelectorAll('*').forEach(el => {
    const r = el.getBoundingClientRect();
    if (r.width > W + 1 || r.right > W + 1) {
      out.push({
        tag: el.tagName.toLowerCase(),
        cls: (el.className && el.className.toString().slice(0,40)) || '',
        w: Math.round(r.width),
        right: Math.round(r.right),
        txt: (el.textContent || '').trim().slice(0, 24)
      });
    }
  });
  return {W, out: out.slice(0, 18)};
}"""

with sync_playwright() as p:
    b = p.chromium.launch(channel='chrome', headless=True)
    opts = dict(p.devices['iPhone 13']); opts['device_scale_factor'] = 1
    ctx = b.new_context(**opts)
    pg = ctx.new_page()
    pg.goto(BASE + '/login')
    pg.fill('input[name=username]', 'teacher')
    pg.fill('input[name=password]', 'teacher123')
    pg.click('button[type=submit]')
    pg.wait_for_load_state('networkidle')
    for path in paths:
        pg.goto(BASE + path)
        pg.wait_for_load_state('networkidle')
        res = pg.evaluate(JS)
        print('=== %s  视口=%s  文档滚动宽=%s' % (path, res['W'], pg.evaluate('document.documentElement.scrollWidth')))
        for o in res['out']:
            print('  %-6s %-28s w=%-5s right=%-5s %s' % (o['tag'], o['cls'], o['w'], o['right'], o['txt']))
    b.close()

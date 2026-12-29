# -*- coding: utf-8 -*-
"""模板语法校验（只 parse，不渲染）"""
import sys
sys.path.insert(0, r'E:\jin\netclass')
from jinja2 import Environment, FileSystemLoader

env = Environment(loader=FileSystemLoader(r'E:\jin\netclass\templates'))
for name in ('practice_preview.html', 'q_view.html', 'exam.html', 'paper.html'):
    try:
        with open(r'E:\jin\netclass\templates' + '\\' + name, encoding='utf-8') as f:
            env.parse(f.read())
        print('OK  ', name)
    except Exception as e:
        print('FAIL', name, e)

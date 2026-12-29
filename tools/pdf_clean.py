# -*- coding: utf-8 -*-
import re
def clean_pre(pre, seq):
    p = pre or ''
    m = re.search(r'(?<!\d)%d\s*[．.]\s*' % seq, p)
    if m: p = p[m.end():]
    else:
        ms = list(re.finditer(r'\d{1,3}\s*[．.]\s*', p))
        if ms: p = p[ms[-1].end():]
    return p.strip()

FOOT = re.compile(r'冀教|期末真题|百题大通关|第\s*\d+\s*页|共\s*\d+\s*页|学生版|教师版|解析版|模拟卷\d*|期末卷\d*|期中卷\d*')
def clean_post(post, seq):
    p = post or ''
    if FOOT.search(p): p = ''
    m = re.search(r'(?<!\d)%d\s*[．.]' % (seq + 1), p)
    if m: p = p[:m.start()]
    p = re.sub(r'[①-⑳]', '', p)
    p = re.sub(r'（\s*）', '', p)
    p = re.sub(r'^[\d，、．.\s]+', '', p)
    p = re.sub(r'[\d，、\s]+’?$', '', p)
    p = re.sub(r'^[，、]+', '', p)
    p = re.sub(r'(?<![一-龥])[A-Da-d](?![一-龥])', '', p) if len(p) < 8 else p
    return p.strip()

def judge(pre, post, seq):
    pre = clean_pre(pre, seq); post = clean_post(post, seq)
    if not (4 <= len(pre) <= 70): return None, 'pre长度'
    if len(post) > 90: return None, 'post过长'
    if re.search(r'[A-D]\s*[．.]', pre): return None, 'pre含选项'
    d = sum(ch.isdigit() for ch in pre)
    if d > len(pre) * 0.45: return None, 'pre数字过多'
    return (pre, post), None

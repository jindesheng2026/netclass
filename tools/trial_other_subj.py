# -*- coding: utf-8 -*-
"""试解析其他科目的几份卷，评估解析器是否吃得下（语文/英语/历史/道法/生物/地理/科学）。"""
import os, sys, time, sqlite3

ROOT = r'E:\jin\netclass'
sys.path.insert(0, ROOT)
os.chdir(ROOT)
import parser

SRC = r'E:\BaiduNetdiskDownload\初中整理266'
SUBJ_DIRS = {
    '语文': ['七上语文', '语文中考专项'],
    '英语': ['七上英语', '英语中考专项'],
    '历史': ['新七上历史', '历史中考专项'],
    '道法': ['新七上道法', '道法中考专项'],
    '生物': ['新七上生物'],
    '地理': ['新七上地理'],
    '科学': ['新七上科学', '科学中考专项'],
}

for subj, dirs in SUBJ_DIRS.items():
    picks = []
    for d in dirs:
        for base in (os.path.join(SRC, '七年级', '七年级上册', d),
                     os.path.join(SRC, '九年级', '中考专项', d)):
            if not os.path.isdir(base):
                continue
            for root, _, files in os.walk(base):
                for f in files:
                    if not f.lower().endswith(('.docx', '.doc', '.pdf')):
                        continue
                    if not any(k in f for k in ('期末', '期中', '答案', '解析')):
                        continue
                    p = os.path.join(root, f)
                    try:
                        sz = os.path.getsize(p)
                    except OSError:
                        continue
                    if sz < 4 * 1024 * 1024:
                        picks.append((sz, p))
                if len(picks) > 40:
                    break
            if len(picks) > 40:
                break
    picks = sorted(picks)[:2]
    if not picks:
        print('%-4s 没找到样本' % subj)
        continue
    for sz, p in picks:
        r = {'id': 900000 + abs(hash(p)) % 99999, 'path': p, 'name': os.path.basename(p),
             'ext': os.path.splitext(p)[1].lower(), 'subject': subj, 'unit': '',
             'stage': '初中', 'grade': '七年级'}
        t = time.time()
        try:
            st, qs, msg, qu = parser.parse_resource(r)
            nans = sum(1 for q in qs if (q.get('answer') or '').strip())
            print('%-4s %-46s %-9s 题 %2d 答 %2d %4.1fs | %s'
                  % (subj, r['name'][:46], st, len(qs), nans, time.time() - t, (msg or '')[:36]))
        except Exception as e:
            print('%-4s %-46s 异常 %s' % (subj, r['name'][:46], str(e)[:50]))

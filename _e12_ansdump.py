# -*- coding: utf-8 -*-
"""打印某卷答案区的板块结构与 entries 键，看板块标题到底长啥样"""
import sys, os, re
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import db as _db
import textkit
import parser

rid = int(sys.argv[1])
r = _db.q1('SELECT * FROM resources WHERE id=?', (rid,))
subj = r['subject'] or ''
media = os.path.join('data', '_dbg_media', str(rid))
os.makedirs(media, exist_ok=True)
lines, imgs = textkit.extract_text_lines(r['path'], media, 'p%d' % rid,
                                         subsup=('化学' in subj or '科学' in subj or '物理' in subj),
                                         rich=False, xaware=False,
                                         absorb=('数学' in subj))
parser.MEDIA_DIR = os.path.abspath('data/media')
start = parser.detect_answer_start(lines)
print('答案区起点：', start, '总行', len(lines))
if start is not None:
    ans = lines[start:]
    for i, ln in enumerate(ans):
        si = parser._sec_index(parser.IMG_RE.sub(' ', ln).lstrip())
        tag = ''
        if si:
            tag = '  <<板块%s 名=%s>>' % (si, parser._sec_name(ln))
        if len(ln.strip()) < 90:
            print('%3d %s%s' % (i, ln.strip()[:88], tag))

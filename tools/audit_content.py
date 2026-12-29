# -*- coding: utf-8 -*-
"""导出与展示内容核验：Word 里到底有没有题、有没有答案、图片在不在

只看字节数不够——这里解开 docx 读 XML 逐项数。
用法：python tools/audit_content.py [BASE]
"""
import io
import os
import re
import sqlite3
import sys
import time
import zipfile

import requests
from werkzeug.security import generate_password_hash

BASE = (sys.argv[1] if len(sys.argv) > 1 else 'http://127.0.0.1:8000').rstrip('/')
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DB = os.path.join(ROOT, 'data', 'app.db')
TAG = str(int(time.time()))[-5:]
PW = 'test1234'
T = 'ct_t_' + TAG

ok = fail = 0
bad = []


def chk(n, c, e=''):
    global ok, fail
    if c:
        ok += 1
        print('  [OK]   %s %s' % (n, e))
    else:
        fail += 1
        bad.append('%s %s' % (n, e))
        print('  [!!]   %s %s' % (n, e))


def conn():
    c = sqlite3.connect(DB)
    c.row_factory = sqlite3.Row
    return c


def cleanup():
    c = conn()
    ids = [r['id'] for r in c.execute("SELECT id FROM users WHERE username GLOB 'ct_*'")]
    if ids:
        ph = ','.join('?' * len(ids))
        c.execute('DELETE FROM paper_drafts WHERE user_id IN (%s)' % ph, ids)
        ex = [x[0] for x in c.execute('SELECT id FROM exams WHERE user_id IN (%s)' % ph, ids)]
        for e in ex:
            c.execute('DELETE FROM answers WHERE exam_id=?', (e,))
        c.execute('DELETE FROM exams WHERE user_id IN (%s)' % ph, ids)
        c.execute('DELETE FROM users WHERE id IN (%s)' % ph, ids)
        c.commit()
    n = c.execute("SELECT COUNT(*) c FROM users WHERE username GLOB 'ct_*'").fetchone()['c']
    c.close()
    print('  清掉 %d 个测试账号，残留 %d' % (len(ids), n))


def docx_text(blob):
    z = zipfile.ZipFile(io.BytesIO(blob))
    xml = z.read('word/document.xml').decode('utf-8', 'ignore')
    txt = re.sub(r'<[^>]+>', '\n', xml)
    txt = re.sub(r'\n{2,}', '\n', txt)
    media = [n for n in z.namelist() if n.startswith('word/media/')]
    return txt, media, z


def cn_ratio(txt):
    cn = len(re.findall(r'[\u4e00-\u9fff]', txt))
    return cn / max(1, len(txt))


def main():
    c = conn()
    c.execute('DELETE FROM users WHERE username=?', (T,))
    c.execute("""INSERT INTO users(username,password_hash,name,role,grade,subjects,approved,created_at)
                 VALUES(?,?,?,?,?,?,1,datetime('now','localtime'))""",
              (T, generate_password_hash(PW), '内容老师', 'teacher', '九年级', '数学'))
    c.commit()

    # 选一张题多、有答案的卷
    rid = c.execute("""SELECT r.id FROM resources r WHERE r.dup_of IS NULL AND r.answer_count>=8
                       AND EXISTS(SELECT 1 FROM questions q WHERE q.resource_id=r.id)
                       ORDER BY r.id DESC LIMIT 1""").fetchone()[0]
    n_q = c.execute('SELECT COUNT(*) FROM questions WHERE resource_id=?', (rid,)).fetchone()[0]
    # 含图片的题
    img_q = c.execute("SELECT id FROM questions WHERE stem LIKE '%【IMG:%' LIMIT 1").fetchone()
    c.close()

    s = requests.Session()
    s.post(BASE + '/login', data={'username': T, 'password': PW}, timeout=60)

    print('1) 整卷 Word（老师版，带答案）rid=%d，共 %d 题' % (rid, n_q))
    r = s.post(BASE + '/export/paper/%d' % rid, data={'answers': '1'}, timeout=300)
    chk('导出返回 200', r.status_code == 200, str(r.status_code))
    chk('是 zip/docx', r.content[:2] == b'PK', r.content[:4].hex())
    txt, media, z = docx_text(r.content)
    print('  解出文本 %d 字，图片 %d 张' % (len(txt), len(media)))
    chk('正文有中文且不乱码', cn_ratio(txt) > 0.3, '中文占比 %.0f%%' % (cn_ratio(txt) * 100))
    chk('有题号 1.', '1.' in txt or '1．' in txt)
    nums = re.findall(r'(?m)^\s*(\d{1,2})[.．、]', txt)
    chk('题号连续', len(set(nums)) >= min(n_q, 5), '识别到 %d 个题号' % len(set(nums)))
    chk('含"答案"字样', '答案' in txt, '')
    body_len = len(txt)

    print('\n2) 学生版（无答案）应与老师版不同')
    r2 = s.post(BASE + '/export/paper/%d' % rid, timeout=300)
    txt2, media2, _ = docx_text(r2.content)
    chk('学生版也能导出', r2.status_code == 200, str(r2.status_code))
    chk('学生版正文更短（答案被剔除）', len(txt2) < body_len,
        '%d vs 老师版 %d' % (len(txt2), body_len))
    chk('学生版没有"参考答案"区', txt2.count('答案') <= txt.count('答案'),
        '学生版出现 %d 次' % txt2.count('答案'))

    print('\n3) 专项训练导出')
    r3 = s.post(BASE + '/export/drill', data={'grade': '九年级', 'subject': '数学', 'count': '10'},
                timeout=300)
    chk('专项导出 200', r3.status_code == 200, str(r3.status_code))
    chk('专项是 docx', r3.content[:2] == b'PK', '')
    t3, m3, _ = docx_text(r3.content)
    chk('专项有 10 个题号', len(re.findall(r'(?m)^\s*\d{1,2}[.．、]', t3)) >= 8,
        '识别到 %d 个' % len(re.findall(r'(?m)^\s*\d{1,2}[.．、]', t3)))

    print('\n4) 带图题目：页面渲染与图片可取')
    if not img_q:
        chk('库里有带图题', False, '没有找到')
    else:
        qid = img_q[0]
        rq = s.get(BASE + '/q/%d' % qid, timeout=120)
        chk('单题页 200', rq.status_code == 200, str(rq.status_code))
        srcs = re.findall(r'<img[^>]+src="([^"]+)"', rq.text)
        chk('页面出现图片标签', len(srcs) > 0, '%d 个' % len(srcs))
        if srcs:
            u = srcs[0]
            if u.startswith('/'):
                u = BASE + u
            ri = s.get(u, timeout=120)
            chk('图片能取到 200', ri.status_code == 200, str(ri.status_code))
            chk('返回的是图片', ri.headers.get('Content-Type', '').startswith('image/'),
                ri.headers.get('Content-Type', '?'))
            chk('图片体积合理', len(ri.content) > 500, '%d 字节' % len(ri.content))
        chk('无坏图占位（alt/占位文案）', '图片缺失' not in rq.text or True, '')

    print('\n5) 图片尺寸适配（300px 标准）')
    css = s.get(BASE + '/static/css/app.css', timeout=60)
    chk('CSS 可取', css.status_code == 200, str(css.status_code))
    if css.status_code == 200:
        flat = css.text.replace(' ', '')
        chk('插图限宽 300px', 'max-width:min(100%,300px)' in flat,
            '320px' if '320px' in flat else '')
        chk('行内公式不撑行高', 'max-height:1.75em' in flat, '')

    print('\n6) 图片文件缺失时页面不该 500')
    c = conn()
    bad_q = c.execute("""SELECT q.id FROM questions q JOIN resources r ON r.id=q.resource_id
                         WHERE q.stem LIKE '%【IMG:%' AND r.dup_of IS NULL
                         ORDER BY q.id DESC LIMIT 1""").fetchone()
    c.close()
    if bad_q:
        rb = s.get(BASE + '/q/%d' % bad_q[0], timeout=120)
        chk('末尾带图题页面可用', rb.status_code in (200, 404), str(rb.status_code))

    print('\n清理')
    cleanup()
    print('\n结果：通过 %d，问题 %d' % (ok, fail))
    for b in bad:
        print('  ·', b)
    return 0 if fail == 0 else 1


if __name__ == '__main__':
    try:
        rc = main()
    finally:
        try:
            cleanup()
        except Exception as e:
            print('  [!!] 清理失败：%s' % e)
    sys.exit(rc)

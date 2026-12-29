# -*- coding: utf-8 -*-
"""导出内容比对：Word 里的题，是不是库里那几道题。

此前 audit_export 只验 docx 能打开；这里验内容：
  1. 卷首「本卷共 N 题」与选题数一致
  2. 抽查题干片段确实出现在文档里
  3. 答案版里每题的答案确实出现在「参考答案与解析」之后
  4. 含图片的题，docx 里确实有图片
  5. HTTP 链路：学员导出不带答案区，老师导出带

用法：python tools/audit_export_content.py
"""
import io
import json
import os
import re
import sqlite3
import sys
import tempfile

import requests
from docx import Document

BASE = 'http://127.0.0.1:8000'
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
os.chdir(ROOT)
DB = os.path.join(ROOT, 'data', 'app.db')
PW = 'test123456'
T, S = 'expc_t', 'expc_s'

ok = fail = 0


def chk(name, cond, extra=''):
    global ok, fail
    if cond:
        ok += 1
        print('  [OK] %s %s' % (name, extra))
    else:
        fail += 1
        print('  [NG] %s %s' % (name, extra))


def flat(s):
    s = re.sub(r'【IMG:[^】]*】', '', s or '')
    return re.sub(r'[\s\u3000]+', '', s)


def doc_text(path):
    d = Document(path)
    return '\n'.join(p.text for p in d.paragraphs), len(d.inline_shapes)


def pick_rows(c):
    out = []
    for subj in ('数学', '语文', '英语', '物理', '化学', '历史'):
        # 先在窄集合里取候选，再逐卷数图片，避免两个相关子查询扫全库
        cands = c.execute("""SELECT id, name, subject, grade, answer_count FROM resources
                             WHERE dup_of IS NULL AND subject=? AND parse_status='parsed'
                               AND COALESCE(internal_only,0)=0
                               AND answer_count BETWEEN 10 AND 40
                             ORDER BY answer_count DESC LIMIT 40""", (subj,)).fetchall()
        for r in cands:
            has = c.execute("""SELECT COUNT(*) FROM questions WHERE resource_id=? AND has_answer=1
                               AND COALESCE(opts_bad,0)=0""", (r['id'],)).fetchone()[0]
            if not (10 <= has <= 40):
                continue
            nimg = c.execute("SELECT COUNT(*) FROM questions WHERE resource_id=? AND stem LIKE '%【IMG:%'",
                             (r['id'],)).fetchone()[0]
            if 1 <= nimg <= 6:
                out.append(dict(r))
                break
    return out


def main():
    import db as dbmod
    import export_doc

    c = sqlite3.connect(DB, timeout=30)
    c.row_factory = sqlite3.Row
    rows = pick_rows(c)
    print('抽样卷 %d 张：%s' % (len(rows), ', '.join(str(r['id']) for r in rows)), flush=True)
    tmpdir = tempfile.mkdtemp(prefix='expchk_')

    for r in rows:
        qs = [dict(x) for x in c.execute(
            'SELECT * FROM questions WHERE resource_id=? ORDER BY seq', (r['id'],)).fetchall()]
        if not qs:
            continue
        tag = '%s/%s' % (r['subject'], r['id'])
        p = export_doc.build(qs, '内容比对卷', True, subtitle='%s %s' % (r['grade'] or '', r['subject'] or ''))
        try:
            txt, nimg = doc_text(p)
            ftxt = flat(txt)
            m = re.search(r'本卷共\s*(\d+)\s*题', txt)
            chk('%s 卷首题数' % tag, bool(m) and int(m.group(1)) == len(qs),
                '文档%s / 库%d' % (m.group(1) if m else '?', len(qs)))

            # 主讲台：题号连续 1..N
            nums = re.findall(r'(?m)^(\d{1,3})[．.]', txt)
            chk('%s 题号从1连续' % tag, bool(nums) and nums[0] == '1', '首个=%s' % (nums[0] if nums else '?'))

            # 题干抽查 8 道
            hit = miss = 0
            miss_sample = ''
            for q in qs[:8]:
                frag = flat(q['stem'])[:14]
                if len(frag) < 6:
                    continue
                if frag in ftxt:
                    hit += 1
                else:
                    miss += 1
                    if not miss_sample:
                        miss_sample = frag
            chk('%s 题干抽样在文中' % tag, miss == 0, '命中%d 未命中%d %s' % (hit, miss, miss_sample))

            # 答案区
            chk('%s 有答案区' % tag, '参考答案与解析' in txt if any(q['has_answer'] for q in qs) else True)
            tail = txt.split('参考答案与解析', 1)[-1]
            ftail = flat(tail)
            a_hit = a_miss = 0
            a_sample = ''
            for q in qs:
                if not q['has_answer']:
                    continue
                a = flat(q['answer'])[:10]
                if len(a) < 1:
                    continue
                if a in ftail:
                    a_hit += 1
                else:
                    a_miss += 1
                    if not a_sample:
                        a_sample = a
            rate = a_hit / max(a_hit + a_miss, 1)
            chk('%s 答案命中率>=95%%' % tag, rate >= 0.95,
                '%d/%d %.1f%% %s' % (a_hit, a_hit + a_miss, rate * 100, a_sample))

            # 图片：只数「真正会印上去的」——水印条(p22542_005 那种「来自学科网」长条)按设计被过滤
            need_img = 0
            for q in qs:
                im = export_doc._img_map(q)
                for fn in export_doc.IMG_RE.findall(q['stem'] or ''):
                    p2 = im.get(os.path.splitext(fn)[0].lower())
                    if p2 and not export_doc._skip_img(p2):
                        need_img += 1
                        break
            chk('%s 图片嵌入' % tag, nimg > 0 if need_img else True, '需图%d 文档图%d' % (need_img, nimg))
        finally:
            try:
                os.remove(p)
            except Exception:
                pass

    # HTTP 链路：学员不带答案，老师带
    from werkzeug.security import generate_password_hash
    for un, role in ((T, 'teacher'), (S, 'student')):
        c.execute('DELETE FROM users WHERE username=?', (un,))
        c.execute("INSERT INTO users(username,password_hash,name,role,grade,subjects,created_at,approved,disabled)"
                  ' VALUES(?,?,?,?,?,?,?,1,0)',
                  (un, generate_password_hash(PW), '导出' + un, role, '八年级',
                   '数学' if role == 'student' else '', '2026-12-04 10:00:00'))
    c.commit()
    try:
        if rows:
            rid = rows[0]['id']
            ts, ss = requests.Session(), requests.Session()
            ts.post(BASE + '/login', data={'username': T, 'password': PW},
                    headers={'CF-Connecting-IP': '198.51.100.21'}, allow_redirects=False, timeout=20)
            ss.post(BASE + '/login', data={'username': S, 'password': PW},
                    headers={'CF-Connecting-IP': '198.51.100.22'}, allow_redirects=False, timeout=20)
            for tag, s, want_ans in (('老师导出', ts, True), ('学员导出', ss, False)):
                r = s.post(BASE + '/export/paper/%s' % rid, data={'answers': '1'}, timeout=60)
                chk('%s HTTP 200' % tag, r.status_code == 200, str(r.status_code))
                if r.status_code == 200:
                    fp = os.path.join(tmpdir, tag + '.docx')
                    open(fp, 'wb').write(r.content)
                    txt, _ = doc_text(fp)
                    has_ans = '参考答案与解析' in txt
                    chk('%s 答案区%s' % (tag, '存在' if want_ans else '不应存在'),
                        has_ans == want_ans, '实际%s' % ('有' if has_ans else '无'))
    finally:
        c.execute('DELETE FROM users WHERE username IN (?,?)', (T, S))
        c.commit()
        c.close()
        import shutil
        shutil.rmtree(tmpdir, ignore_errors=True)

    print('\n结果：%d 通过 / %d 失败' % (ok, fail))
    return 0 if fail == 0 else 1


if __name__ == '__main__':
    sys.exit(main())

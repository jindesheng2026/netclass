# -*- coding: utf-8 -*-
"""给 app.py / ingest.py 加「答案卷入不了池」的闸
1) /paper/<rid>/parse 入口拦住
2) ingest.parse_one 里拦住（后台批量重解析也不会再把答案行当题目写进去）
"""
import shutil, time, io, sys

AP = r'E:\jin\netclass\app.py'
IG = r'E:\jin\netclass\ingest.py'
stamp = time.strftime('%Y%m%d_%H%M%S')


def read_any(p):
    for enc in ('utf-8-sig', 'utf-8'):
        try:
            return open(p, encoding=enc).read(), enc
        except UnicodeDecodeError:
            continue
    raise SystemExit('读不了 ' + p)


def write_any(p, txt, enc):
    open(p, 'w', encoding=enc, newline='').write(txt)


# ---- app.py ----
a, enc = read_any(AP)
old = """    r = db.q1('SELECT parse_status FROM resources WHERE id=?', (rid,))
    if r and r['parse_status'] == 'notpaper':"""
new = """    r = db.q1('SELECT parse_status, is_answer_key FROM resources WHERE id=?', (rid,))
    if r and r['is_answer_key']:
        flash('这卷已标为答案卷（整卷只有答案、没有题干），解析会把答案行当题目写进题库，已拦下。'
              '真要重解析，先把 resources.is_answer_key 清零。')
        return redirect(url_for('paper', rid=rid))
    if r and r['parse_status'] == 'notpaper':"""
if 'is_answer_key' in a:
    print('app.py 已有答案卷闸，跳过')
else:
    assert old in a, 'app.py 锚点没找到'
    shutil.copy2(AP, AP + '.bak_%s' % stamp)
    a = a.replace(old, new, 1)
    write_any(AP, a, enc)
    compile(a, AP, 'exec')
    print('app.py 已加闸，语法校验通过（备份 .bak_%s）' % stamp)

# ---- ingest.py ----
b, enc2 = read_any(IG)
old2 = """    if r['parse_status'] == 'review' and not force:"""
new2 = """    if r.get('is_answer_key'):
        return {'ok': False, 'status': 'noanswer', 'count': r['question_count'],
                'msg': '这卷已标为答案卷（仅存答案、无题干），跳过解析不入池'}
    if r['parse_status'] == 'review' and not force:"""
if 'is_answer_key' in b:
    print('ingest.py 已有答案卷闸，跳过')
else:
    assert old2 in b, 'ingest.py 锚点没找到'
    shutil.copy2(IG, IG + '.bak_%s' % stamp)
    b = b.replace(old2, new2, 1)
    write_any(IG, b, enc2)
    compile(b, IG, 'exec')
    print('ingest.py 已加闸，语法校验通过（备份 .bak_%s）' % stamp)

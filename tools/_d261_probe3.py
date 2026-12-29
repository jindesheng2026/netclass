# -*- coding: utf-8 -*-
"""试点探针：3 卷答案段长什么样"""
import sys, sqlite3, re
sys.path.insert(0, r'E:\jin\netclass')
sys.stdout.reconfigure(encoding='utf-8')
import textkit

con = sqlite3.connect(r'E:\jin\netclass\data\app.db')
con.row_factory = sqlite3.Row

for rid in (5199, 31535, 43829):
    r = con.execute('SELECT id,name,path,ext FROM resources WHERE id=?', (rid,)).fetchone()
    print('\n================ %s  %s ================' % (rid, r['name'][:50]))
    try:
        lines, _ = textkit.extract_text_lines(r['path'], r'E:\jin\netclass\data\media\_probe261', 'p%d' % rid)
    except Exception as e:
        print('  抽取失败:', e); continue
    print('  行数 %d' % len(lines))
    # 找答案段的起点
    hits = [i for i, t in enumerate(lines) if re.search(r'参考答案|答案与解析|【答案】|答案：|参考答案及评分', t or '')]
    print('  答案段候选行:', hits[-5:] if hits else '无')
    if hits:
        st = hits[-1]
        print('  --- 从第 %d 行起 30 行 ---' % st)
        for i in range(st, min(st + 30, len(lines))):
            print('   %3d %r' % (i, (lines[i] or '')[:78]))
    # 题干里是否残留答案（选项后 括号）
    print('  --- 题干样例 3 行 ---')
    for t in lines[:3]:
        print('   %r' % (t or '')[:80])

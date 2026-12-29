# -*- coding: utf-8 -*-
"""诊断：为什么"可救"卷里的答案没挂到题上
对抽出的卷，打印 题号/has_answer 分布 + 原卷答案区前几行
"""
import io, os, sqlite3, sys
sys.path.insert(0, r'E:\jin\netclass')
os.chdir(r'E:\jin\netclass')
import textkit

DB = r'E:\jin\netclass\data\app.db'
con = sqlite3.connect('file:%s?mode=ro' % DB, uri=True)
con.row_factory = sqlite3.Row

rids = [int(x) for x in sys.argv[1:]]
for rid in rids:
    r = con.execute('SELECT path,name,answer_count,question_count FROM resources WHERE id=?', (rid,)).fetchone()
    qs = con.execute('SELECT seq,has_answer,substr(COALESCE(answer,""),1,24) a FROM questions '
                     'WHERE resource_id=? AND pickable=1 ORDER BY seq,id', (rid,)).fetchall()
    print('=' * 70)
    print(u'卷%d %s' % (rid, (r['name'] or '')[:50]))
    print(u'  题 %d，有答案 %d，资源 answer_count=%s' % (len(qs), sum(1 for x in qs if x['has_answer']), r['answer_count']))
    seqs = [(x['seq'], x['has_answer']) for x in qs]
    print(u'  前 25 题: ' + ' '.join('%s%s' % (s, '√' if h else '×') for s, h in seqs[:25]))
    try:
        lines, _ = textkit.extract_text_lines(r['path'], None, 'chk')
    except Exception as e:
        print('  读原卷失败', e)
        continue
    # 找答案区
    idx = None
    for i, t in enumerate(lines):
        if t and any(k in t for k in (u'参考答案', u'答案', u'解析')):
            if len(t) < 40:
                idx = i
                break
    print(u'  原卷行数 %d，答案区起点 %s' % (len(lines), idx))
    if idx is not None:
        for t in lines[idx:idx + 6]:
            print(u'    | ' + (t or '')[:86])
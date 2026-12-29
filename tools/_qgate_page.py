# -*- coding: utf-8 -*-
"""抽样：按 flag 取几道题，打印题面原文 + 渲染页面（确认命中是真坏题，且页面不炸）"""
import json
import sqlite3
import sys

sys.path.insert(0, r'E:\jin\netclass')
import app as A

DB = r'E:\jin\netclass\data\app.db'


def show(c, flag, n=8, inpool=True):
    q = ("SELECT f.qid, f.detail, q.resource_id rid, q.seq, q.qtype, q.stem, q.answer, q.analysis, q.options, r.name "
         "FROM quality_flags f JOIN questions q ON q.id=f.qid JOIN resources r ON r.id=q.resource_id "
         "WHERE f.flag=? AND f.active=1 " + ("AND q.pickable=1 " if inpool else "") +
         "ORDER BY q.id LIMIT ?")
    print('\n===== %s（在池）=====' % flag)
    for row in c.execute(q, (flag, n)):
        print('-' * 70)
        print('#%d 卷%d %s  seq=%s %s' % (row['qid'], row['rid'], row['name'][:40], row['seq'], row['qtype']))
        print('  detail: %s' % row['detail'])
        print('  题干[%d]: %s' % (len(row['stem'] or ''), (row['stem'] or '').replace('\n', '\\n')[:300]))
        print('  答案: %s' % (row['answer'] or '')[:150])
        print('  选项: %s' % (row['options'] or '')[:150])
        print('  解析[%d]: %s' % (len(row['analysis'] or ''), (row['analysis'] or '').replace('\n', '\\n')[:150]))


def render(c, flag, n=3):
    print('\n----- 渲染 %s -----' % flag)
    ok = 0
    for row in c.execute("SELECT q.id FROM quality_flags f JOIN questions q ON q.id=f.qid "
                         "WHERE f.flag=? AND f.active=1 ORDER BY q.id LIMIT ?", (flag, n)):
        qid = row[0]
        q = c.execute('SELECT * FROM questions WHERE id=?', (qid,)).fetchone()
        q = dict(q)
        r = dict(c.execute('SELECT * FROM resources WHERE id=?', (q['resource_id'],)).fetchone())
        try:
            with A.app.test_request_context('/'):
                A.render_template('q_view.html', u={'name': '金老师'}, q=q, r=r,
                                  opts=json.loads(q['options'] or '[]'), sibs=[], hide_ans=False)
            ok += 1
        except Exception as e:
            print('  #%d 渲染异常：%s' % (qid, e))
    print('  渲染通过 %d/%d' % (ok, n))


def main():
    c = sqlite3.connect(DB, timeout=120)
    c.row_factory = sqlite3.Row
    for f in ('empty_stem', 'stem_long', 'footer', 'ans_is_stem', 'mix_opt', 'relic_stem',
              'stem_tail_open', 'analysis_mixed'):
        show(c, f, 6)
    for f in ('empty_stem', 'stem_long', 'footer'):
        render(c, f, 3)
    c.close()


if __name__ == '__main__':
    main()

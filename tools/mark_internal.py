# -*- coding: utf-8 -*-
"""把版权 C 档卷标记为「仅内部教研」，学生端不可见、不可考。

用法：
  python tools/mark_internal.py           # 按 copyright_tier 里 C 档打标
  python tools/mark_internal.py --undo    # 全部取消
  python tools/mark_internal.py --stat    # 只看统计
"""
import os
import sys
import sqlite3

DB = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'data', 'app.db')


def main():
    db = sqlite3.connect(DB)
    cols = [r[1] for r in db.execute('PRAGMA table_info(resources)')]
    if 'internal_only' not in cols:
        db.execute('ALTER TABLE resources ADD COLUMN internal_only INTEGER DEFAULT 0')
        db.commit()
        print('已给 resources 增加 internal_only 字段')

    if '--undo' in sys.argv:
        n = db.execute('UPDATE resources SET internal_only=0 WHERE COALESCE(internal_only,0)<>0').rowcount
        db.commit()
        print('已取消标记 %d 卷' % n)
    elif '--stat' not in sys.argv:
        rows = db.execute("SELECT resource_id FROM copyright_tier WHERE tier='C'").fetchall()
        ids = [r[0] for r in rows]
        db.execute('UPDATE resources SET internal_only=0 WHERE COALESCE(internal_only,0)<>0')
        db.executemany('UPDATE resources SET internal_only=1 WHERE id=?', [(i,) for i in ids])
        db.commit()
        print('已标记内部卷 %d 份' % len(ids))

    r = db.execute('''SELECT COUNT(*) c, COALESCE(SUM(question_count),0) q FROM resources
                      WHERE COALESCE(internal_only,0)=1''').fetchone()
    pub = db.execute('''SELECT COUNT(*) c FROM resources WHERE COALESCE(internal_only,0)=0
                        AND COALESCE(dup_of,0)=0''').fetchone()
    print('内部卷：%d 份，%d 题；公开卷：%d 份' % (r[0], r[1], pub[0]))
    for row in db.execute('''SELECT subject, COUNT(*) c FROM resources
                             WHERE COALESCE(internal_only,0)=1 GROUP BY subject ORDER BY c DESC LIMIT 6'''):
        print('  %-6s %d 卷' % (row[0] or '(无)', row[1]))
    db.close()


if __name__ == '__main__':
    main()

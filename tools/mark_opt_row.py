# -*- coding: utf-8 -*-
"""标记「选项串行」的选择题：选项里塞进了后续小问 / 解析 / 下一道题。

症状：某个选项特别长（如把 ①②③ 小问、第二题题干、'【思路点拨】' 全塞进最后一个选项），
导出成 Word 就是一大坨连着的文字，学生没法做。这类题按单题卖会砸口碑，统一打 opts_bad=1
移出组卷池，但不删题、不改选项原文，随时可 --undo。

用法：
    python tools/mark_opt_row.py                 # 预演，只打印
    python tools/mark_opt_row.py --cz            # 只预演初中数学（卡密组卷池）
    python tools/mark_opt_row.py --cz --run      # 初中数学真正写库（自动留档）
    python tools/mark_opt_row.py --undo          # 按留档还原 opts_bad
"""
import os
import re
import sys
import csv
import json
import sqlite3
from datetime import datetime

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DB = os.path.join(ROOT, 'data', 'app.db')
ARCH = os.path.join(ROOT, 'data', '_标坏_选项串行_留档.csv')

LEAK = re.compile(r'【\s*(?:思路点拨|解题过程|思路分析|考点|分析|解答|详解|点睛|点评|答案|小问)\s*】'
                  r'|思路解析|名师详解|方法或规律点拨|点拨[:：]|答案[:：]|分析[:：]|考点[:：]'
                  r'|巩固练习|强化类训练')
MARK = re.compile(r'[①②③④⑤]')
IMG = re.compile(r'【IMG:[^】]*】')


def net(x):
    """去掉图片占位符后的净字数——【IMG:p1_2.png】这种占位符会假装成 20 多个字"""
    return len(IMG.sub('', str(x)).strip())


def judge(ol):
    """返回 (是否坏, 原因)"""
    if not ol or len(ol) < 3:
        return False, ''
    mx = max(net(x) for x in ol)
    if mx > 80:
        return True, '选项超长(%d字)' % mx
    if LEAK.search(' '.join(str(x) for x in ol)):
        return True, '选项含解析片段'
    if any(MARK.search(str(x)) and len(MARK.findall(str(x))) >= 2 and net(x) > 40 and '。' in str(x) for x in ol):
        return True, '单选项含多个小问'
    return False, ''


def main():
    run = '--run' in sys.argv
    undo = '--undo' in sys.argv
    con = sqlite3.connect(DB)
    con.row_factory = sqlite3.Row

    if undo:
        if not os.path.exists(ARCH):
            print('没有留档，无法还原：%s' % ARCH)
            return
        n = 0
        with open(ARCH, encoding='utf-8-sig') as f:
            for row in csv.DictReader(f):
                con.execute('UPDATE questions SET opts_bad=? WHERE id=?',
                            (int(row['原opts_bad'] or 0), int(row['id'])))
                n += 1
        con.commit()
        print('已还原 %d 道题的 opts_bad' % n)
        return

    rows = con.execute('''SELECT q.id, q.resource_id, q.qtype, q.options
                          FROM questions q JOIN resources r ON r.id=q.resource_id
                          WHERE q.qtype IN ('multi','choice') AND COALESCE(q.opts_bad,0)=0
                          ''' + ("AND r.subject='数学' AND r.grade LIKE '%年级' "
                                 "AND r.dup_of IS NULL AND COALESCE(r.internal_only,0)=0 "
                                 "AND q.has_answer=1" if ('--cz' in sys.argv) else '')).fetchall()
    print('检查选择题 %d 道%s' % (len(rows), '（初中数学）' if '--cz' in sys.argv else '（全库）'))
    hits = []
    for r in rows:
        try:
            ol = json.loads(r['options'] or '[]')
        except Exception:
            continue
        bad, why = judge(ol)
        if bad:
            hits.append((r['id'], r['resource_id'], r['qtype'], why,
                         max((net(x) for x in ol), default=0),
                         str(ol[-1])[:160]))
    print('命中 %d 道' % len(hits))
    for h in hits[:8]:
        print('  #%d rid=%s %s | %s | 末项: %s' % (h[0], h[1], h[2], h[3], h[5][:60]))

    if not run:
        print('\n预演结束。执行请加 --run（会先留档到 data/_标坏_选项串行_留档.csv）')
        return

    new = not os.path.exists(ARCH)
    with open(ARCH, 'a', newline='', encoding='utf-8-sig') as f:
        w = csv.writer(f)
        if new:
            w.writerow(['id', 'resource_id', 'qtype', '原因', '最长选项字数', '原opts_bad', '末项预览', '时间'])
        now = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        for h in hits:
            w.writerow([h[0], h[1], h[2], h[3], h[4], 0, h[5], now])
    con.executemany('UPDATE questions SET opts_bad=1 WHERE id=?', [(h[0],) for h in hits])
    # 坏选项题也要退出可选题池，否则组卷还会抽到（规则见 pick_rules.py）
    con.executemany('UPDATE questions SET pickable=0 WHERE id=?', [(h[0],) for h in hits])
    con.commit()
    print('已标 %d 道为 opts_bad=1，留档写进 %s' % (len(hits), ARCH))
    left = con.execute('''SELECT COUNT(*) FROM questions q JOIN resources r ON r.id=q.resource_id
                          WHERE q.qtype IN ('multi','choice') AND COALESCE(q.opts_bad,0)=0
                            AND r.subject='数学' AND r.grade LIKE '%年级'
                            AND r.dup_of IS NULL AND COALESCE(r.internal_only,0)=0
                            AND q.has_answer=1''').fetchone()[0]
    print('初中数学可用选择题剩下 %d 道' % left)


if __name__ == '__main__':
    main()

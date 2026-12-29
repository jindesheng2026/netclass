# -*- coding: utf-8 -*-
import sqlite3, json
c = sqlite3.connect(r'E:\jin\netclass\data\app.db')
c.row_factory = sqlite3.Row
IDS = [2144691, 2123359, 1845160]
for qid in IDS:
    r = c.execute('SELECT * FROM questions WHERE id=?', (qid,)).fetchone()
    if not r:
        print('#%d 不存在' % qid); continue
    res = c.execute('SELECT id,name,path,ext,subject,stage,grade,parse_status FROM resources WHERE id=?',
                    (r['resource_id'],)).fetchone()
    print('=' * 70)
    print('#%d  rid=%s seq=%s src_seq=%s' % (qid, r['resource_id'], r['seq'], r['src_seq']))
    print('卷: %s' % ((res['name'] or '')[:60] if res else '?'))
    print('路径: %s' % (res['path'] if res else '?'))
    print('科目: %s %s %s | status=%s' % (res['subject'] if res else '', res['stage'] if res else '',
                                        res['grade'] if res else '', res['parse_status'] if res else ''))
    print('类型:%s 答案:[%s] has_answer=%s opts_bad=%s txt_bad=%s' % (
        r['qtype'], (r['answer'] or '')[:40], r['has_answer'], r['opts_bad'], r['txt_bad']))
    print('选项(%d): %s' % (len(json.loads(r['options'] or '[]')), (r['options'] or '')[:300]))
    print('题干(%d字):\n%s' % (len(r['stem'] or ''), (r['stem'] or '')[:500]))
    print('解析(%d字): %s' % (len(r['analysis'] or ''), (r['analysis'] or '')[:200]))

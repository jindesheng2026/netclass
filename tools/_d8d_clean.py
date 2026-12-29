import sqlite3, sys, re, json, os, time
sys.stdout.reconfigure(encoding='utf-8')
DB = r'E:\jin\netclass\data\app.db'
APPLY = '--apply' in sys.argv
NEW = ','.join(str(x) for x in range(738903, 738918))
c = sqlite3.connect(DB); c.row_factory = sqlite3.Row

def clean(a):
    if not a: return a
    o = a
    a = re.sub(r'^[ \t]*第?\d{0,4}[ \t]*页[ \t]*$', '', a)   # 整条只有页脚 → 置空
    a = re.sub(r'[ \t]*【IMG:[^】]*】[ \t]*', ' ', a)      # 答案里图标记 → 空格
    a = re.sub(r'\n[ \t]*第?\d{0,4}[ \t]*页[ \t]*$', '', a)   # 独立末行的页脚“页”
    a = re.sub(r'[ \t]+第?\d{0,4}[ \t]*页[ \t]*$', '', a)     # 同行尾部的页脚“页”
    a = re.sub(r'[ \t]{2,}', ' ', a).strip()
    return a if a != o else None

todo = []
for r in c.execute("""SELECT id, resource_id, answer FROM questions WHERE resource_id IN (%s)
                      AND (answer LIKE '%%【IMG%%' OR answer LIKE '%%页')""" % NEW):
    na = clean(r['answer'])
    if na is not None:
        todo.append((r['id'], r['resource_id'], r['answer'], na))
print('待清 %d 条' % len(todo))
for i, r in enumerate(todo, 1):
    print('#%d 卷%d\n  旧: %r\n  新: %r' % (r[0], r[1], r[2][-70:], r[3][-70:]))
if APPLY and todo:
    bk = r'E:\jin\netclass\data\backup\D8D_答案清洗_%s.json' % time.strftime('%Y%m%d_%H%M%S')
    json.dump([{'id': r[0], 'old': r[2], 'new': r[3]} for r in todo], open(bk, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    for r in todo:
        c.execute('UPDATE questions SET answer=? WHERE id=?', (r[3], r[0]))
        if not r[3]:
            c.execute('UPDATE questions SET has_answer=0, pickable=0 WHERE id=?', (r[0],))
    c.commit()
    print('已写库，备份:', bk)

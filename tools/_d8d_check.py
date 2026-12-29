import sqlite3, json, os, sys
sys.stdout.reconfigure(encoding='utf-8')
DB = r'E:\jin\netclass\data\app.db'
MED = r'E:\jin\netclass\data\media'
con = sqlite3.connect(DB); con.row_factory = sqlite3.Row
rp = sorted([f for f in os.listdir(r'E:\jin\netclass\data\backup') if f.startswith('D8D_入库')])[-1]
bk = json.load(open(os.path.join(r'E:\jin\netclass\data\backup', rp), encoding='utf-8'))['rows']
print('备份:', rp, '卷数:', len(bk))
print('%-8s %-40s %4s %4s %5s %4s %5s %4s' % ('rid','name','nq','ans','pick','dup','imgs','miss'))
T=[0]*6
for b in bk:
    rid = b['rid']
    r = con.execute('SELECT * FROM resources WHERE id=?', (rid,)).fetchone()
    if not r: print(rid, 'MISSING'); continue
    q = con.execute("SELECT COUNT(*), SUM(has_answer), SUM(pickable) FROM questions WHERE resource_id=?", (rid,)).fetchone()
    nq, ans, pk = q[0], q[1] or 0, q[2] or 0
    dupp = con.execute("SELECT COUNT(*) FROM quality_flags WHERE rid=? AND flag='dup_in_bank' AND active=1", (rid,)).fetchone()[0]
    md = os.path.join(MED, str(rid))
    files = set(os.listdir(md)) if os.path.isdir(md) else set()
    nimg = miss = 0
    for row in con.execute("SELECT images FROM questions WHERE resource_id=? AND images NOT IN ('','[]')", (rid,)):
        try: arr = json.loads(row[0])
        except Exception: arr = []
        for f in arr:
            nimg += 1
            if f not in files: miss += 1
    print('%-8s %-40s %4d %4d %5d %4d %5d %4d' % (rid, r['name'][:40], nq, ans, pk, dupp, nimg, miss))
    T[0]+=nq; T[1]+=ans; T[2]+=pk; T[3]+=dupp; T[4]+=nimg; T[5]+=miss
disk = sum(len(os.listdir(os.path.join(MED, str(b['rid'])))) for b in bk if os.path.isdir(os.path.join(MED, str(b['rid']))))
print('合计 题%d 答案%d 可抽%d 重复%d 引用图%d 缺图%d 磁盘文件%d' % (T[0],T[1],T[2],T[3],T[4],T[5],disk))
print('---')
print('总题:', con.execute('SELECT COUNT(*) FROM questions').fetchone()[0],
      '可抽:', con.execute('SELECT COUNT(*) FROM questions WHERE pickable=1').fetchone()[0])
print('七下新卷:', con.execute("SELECT COUNT(*) FROM resources WHERE name LIKE '%（新增·七下）%'").fetchone()[0],
      '其中 dup_of 非空:', con.execute("SELECT COUNT(*) FROM resources WHERE name LIKE '%（新增·七下）%' AND dup_of IS NOT NULL").fetchone()[0])
print('parse_status 分布:', con.execute("SELECT parse_status, COUNT(*) FROM resources WHERE name LIKE '%（新增·七下）%' GROUP BY 1").fetchall())
print('answer_missing 台账:', con.execute("SELECT COUNT(*) FROM quality_flags WHERE flag='answer_missing' AND source='d8d'").fetchone()[0])

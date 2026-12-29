import sqlite3
c = sqlite3.connect(r'E:\jin\netclass\data\app.db')
c.row_factory = sqlite3.Row
try:
    rows = c.execute("""SELECT flag, sev, COUNT(*) n, SUM(CASE WHEN active=1 THEN 1 ELSE 0 END) act
                        FROM quality_flags GROUP BY flag, sev ORDER BY n DESC""").fetchall()
    for r in rows:
        print('%-20s sev=%d  %8d  有效 %d' % (r['flag'], r['sev'], r['n'], r['act']))
except Exception as e:
    print('ERR', e)
print('池', c.execute('SELECT COUNT(*) FROM questions WHERE pickable=1').fetchone()[0])

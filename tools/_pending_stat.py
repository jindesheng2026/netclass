import sqlite3
c = sqlite3.connect(r'E:\jin\netclass\data\app.db')
c.row_factory = sqlite3.Row
q = """SELECT ext, COUNT(*) n, SUM(CASE WHEN COALESCE(question_count,0)=0 THEN 1 ELSE 0 END) zero
       FROM resources WHERE dup_of IS NULL AND parse_status IN ('pending','failed','scanned')
       GROUP BY ext ORDER BY n DESC"""
print('未出题池（pending/failed/scanned）：')
for r in c.execute(q):
    print('  %-6s %5d 张，其中 0 题 %5d' % (r['ext'] or '?', r['n'], r['zero']))
q2 = """SELECT parse_status, COUNT(*) n FROM resources
        WHERE dup_of IS NULL AND parse_satus IS NULL"""
print()
print('pending 明细：')
for r in c.execute("SELECT parse_status, COUNT(*) n FROM resources WHERE dup_of IS NULL AND parse_status='pending' GROUP BY 1"):
    print('  %s %d' % (r['parse_status'], r['n']))
print()
for r in c.execute("""SELECT COALESCE(grade,'?') g, COUNT(*) n FROM resources
                      WHERE dup_of IS NULL AND parse_status='pending' GROUP BY 1 ORDER BY n DESC LIMIT 12"""):
    print('  pending %-6s %d' % (r['g'], r['n']))
print()
for r in c.execute("""SELECT COALESCE(subject,'?') s, COUNT(*) n FROM resources
                      WHERE dup_of IS NULL AND parse_status='pending' GROUP BY 1 ORDER BY n DESC"""):
    print('  pending %-6s %d' % (r['s'], r['n']))

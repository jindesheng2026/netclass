import sqlite3, sys
sys.stdout.reconfigure(encoding='utf-8')
c = sqlite3.connect(r'E:\jin\netclass\data\app.db')
print('index:', [(r[1], r[2]) for r in c.execute("PRAGMA index_list('questions')")])
print('rows:', c.execute('select count(*) from questions').fetchone()[0])
print('answers:', c.execute('select count(*) from questions where answer is not null and length(answer)>0').fetchone()[0])
print('hasans:', c.execute('select count(*) from questions where has_answer=1').fetchone()[0])
print('nulled:', c.execute("select count(*) from quality_flags where flag='answer_nulled'").fetchone()[0])

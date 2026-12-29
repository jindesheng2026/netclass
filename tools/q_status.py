# -*- coding: utf-8 -*-
import os, sys
ROOT = r'E:\jin\netclass'
sys.path.insert(0, ROOT); os.chdir(ROOT)
import db
db.connect()
def show(sql, cols):
    print(sql.split('from')[0].strip()[:60])
    for r in db.qall(sql):
        vals = [r[c] for c in cols] if isinstance(r, dict) else list(r)
        print('  ' + ' | '.join(str(v) for v in vals))
    print()

show("""select parse_status, coalesce(nullif(subject,''),'空') subject, count(*) n,
        sum(question_count) q, sum(answer_count) a
        from resources where path like 'E:\\BaiduNetdiskDownload\\初中整理266%'
        group by 1,2 order by 1, n desc""", ['parse_status','subject','n','q','a'])

show("""select parse_status, coalesce(nullif(subject,''),'空') subject, count(*) n
        from resources where path like 'E:\\BaiduNetdiskDownload\\初中整理266%'
        and lower(ext) in ('.doc','.docx','.pdf') group by 1,2 order by 1, n desc""",
     ['parse_status','subject','n'])

show("""select substr(path,1,42) p, count(*) n from resources
        where parse_status in ('pending','failed') group by 1 order by n desc limit 15""", ['p','n'])

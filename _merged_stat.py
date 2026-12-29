import sys
sys.path.insert(0,r'E:\jin\netclass')
import db
with db.db() as c:
    q = """select count(*) n from resources r where r.subject like '%数学%' and r.parse_status='parsed'
           and r.question_count between 5 and 30
           and (select avg(length(q.stem)) from questions q where q.resource_id=r.id) >= 250"""
    print('疑似「整卷被并」卷（题5-30 且平均题干≥250字）:', c.execute(q).fetchone()[0])
    q2 = """select count(*) n from resources r where r.subject like '%数学%' and r.parse_status='parsed'
            and (select avg(length(q.stem)) from questions q where q.resource_id=r.id) >= 250"""
    print('全库平均题干≥250字的数学卷:', c.execute(q2).fetchone()[0])
    print('数学 parsed 且有题:', c.execute("select count(*) from resources where subject like '%数学%' and parse_status='parsed' and question_count>0").fetchone()[0])

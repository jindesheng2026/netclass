import sys; sys.path.insert(0,r"E:\jin\netclass")
import db
print(db.qall("select grade,count(*) c from resources where question_count>0 group by grade order by c desc limit 10"))
print(db.qall("select subject,count(*) c from resources where question_count>0 group by subject order by c desc limit 10"))
print("联合:",db.q1("select count(*) c from resources where question_count>0 and grade='初中' and subject='数学'"))
print("带状态:",db.q1("select count(*) c from resources where question_count>0 and grade='初中' and subject='数学' and parse_status in ('parsed','noanswer')"))

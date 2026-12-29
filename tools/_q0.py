import sys, re, os, sqlite3, json
sys.path.insert(0, r'E:\jin\netclass'); os.chdir(r'E:\jin\netclass')
import db
db.connect()
n = db.q1("select count(*) n from questions")['n']
print('题目总数', n)
def c(sql, args=()):
    return db.q1(sql, args)['n']
print('--- SQL 可直接统计的 ---')
print('空题干      ', c("select count(*) n from questions where stem is null or trim(stem)=''"))
print('极短题干<6  ', c("select count(*) n from questions where length(trim(stem))<6"))
print('choice无选项', c("select count(*) n from questions where qtype='choice' and (options is null or trim(options)='' or options='[]')"))
print('choice选项<2', c("select count(*) n from questions where qtype='choice' and options is not null and options<>'' and options not like '[]%' and (length(options)-length(replace(options,'|','')) < 1)"))
print('opts_bad=1  ', c("select count(*) n from questions where opts_bad=1"))
print('cond_bad=1  ', c("select count(*) n from questions where cond_bad=1"))
print('pickable=0  ', c("select count(*) n from questions where pickable=0"))
print('有答案      ', c("select count(*) n from questions where has_answer=1"))

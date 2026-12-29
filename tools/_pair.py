import sqlite3,re
c=sqlite3.connect(r"E:\jin\netclass\data\app.db")
print("=== failed 原因 top 12 ===")
for msg,n in c.execute("select substr(coalesce(parse_msg,'(空)'),1,60),count(*) from resources where parse_status='failed' group by 1 order by 2 desc limit 12"):
    print("%6d  %s" % (n,msg))
print()
# 考试版 noanswer 与 failed 配对
noans={}
for rid,name,qc in c.execute("select id,name,question_count from resources where parse_status='noanswer'"):
    k=re.sub(r'[（(](?:考试版|原卷版|学生版|教师版)[)）]|\.(docx?|pdf|pptx?)$','',name or '')
    k=re.sub(r'[\s\-—_（）()【】\[\]]','',k)
    noans[k]=rid
pairs=[]
for rid,name,qc in c.execute("select id,name,question_count from resources where parse_status='failed'"):
    k=re.sub(r'[（(](?:答题纸|答题卡|答案|解析版|答案解析)[)）]|\.(docx?|pdf|pptx?)$','',name or '')
    k=re.sub(r'[\s\-—_（）()【】\[\]]','',k)
    if k in noans:
        pairs.append((noans[k],rid,name[:46]))
print("可配对的 failed 卷:", len(pairs))
for p in pairs[:6]: print("  考试版#%d <-> 失败#%d  %s" % p)

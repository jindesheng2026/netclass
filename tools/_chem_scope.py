import sqlite3, collections, os
c = sqlite3.connect(r"E:\jin\netclass\data\app.db"); c.row_factory = sqlite3.Row
print("化学资源按状态：")
for r in c.execute("select parse_status, count(*) n from resources where subject='化学' group by parse_status order by n desc"):
    print("  %-10s %d" % (r[0], r[1]))
print("\n化学资源按 ext：")
for r in c.execute("select ext, count(*) n from resources where subject='化学' group by ext order by n desc"):
    print("  %-6s %d" % (r[0], r[1]))
print("\n化学 卷名含'试卷/模拟/中考/期末/期中/单元' 的：")
for r in c.execute("""select parse_status, count(*) n from resources where subject='化学'
   and (name like '%试卷%' or name like '%模拟%' or name like '%中考%' or name like '%期末%'
        or name like '%期中%' or name like '%单元%' or name like '%测试%') group by parse_status order by n desc"""):
    print("  %-10s %d" % (r[0], r[1]))
print("\n化学 近三天新入库：")
for r in c.execute("select id,name,ext,parse_status,question_count from resources where subject='化学' order by id desc limit 5"):
    print("  #%s %s %s %s 题%s" % (r[0], r[1][:40], r[2], r[3], r[4]))
print("\n化学 distinct 目录 Top8：")
for r in c.execute("select substr(path,1,length(path)-length(name)-1) d, count(*) n from resources where subject='化学' group by d order by n desc limit 8"):
    print("  %-70s %d" % (r[0][-70:], r[1]))

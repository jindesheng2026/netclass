import fitz, re
p=r'E:\BaiduNetdiskDownload\初中整理266\八年级\八年级上册\八上数学\人教版\【人教】八上数学一课一练-新版\14.3 角的平分线（分层练习）.pdf'
d=fitz.open(p)
print('pages',d.page_count)
for i in range(min(3,d.page_count)):
    t=d[i].get_text()
    print('==== page',i+1,'len',len(t))
    print(re.sub(r'\n{2,}','\n',t)[:1800])

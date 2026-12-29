import csv,json,re,random,sqlite3
rows=list(csv.DictReader(open(r"E:\jin\netclass\data\export\指数修复_20261205.csv",encoding='utf-8-sig')))
print("总计",len(rows))
c=sqlite3.connect(r"E:\jin\netclass\data\app.db")
random.seed(3)
for r in random.sample(rows,10):
    an=c.execute("select analysis from questions where id=?",(r['题id'],)).fetchone()[0] or ''
    print("#%s 卷%s"%(r['题id'],r['卷id']))
    if r['原题干']!=r['新题干']:
        print("  T: %r"%(r['原题干'][:80]))
        print("  ->: %r"%(r['新题干'][:80]))
    if r['原选项']!=r['新选项']:
        print("  O: %r"%(r['原选项'][:80]))
        print("  ->: %r"%(r['新选项'][:80]))
    if r['原题干']==r['新题干'] and r['原选项']==r['新选项']:
        m=re.search(r'.{0,18}\)[23](?!\d).{0,12}',an)
        print("  A片段: %r"%(m.group(0) if m else an[:70]))

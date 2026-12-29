import sys, os, re, sqlite3
sys.path.insert(0, r'E:\jin\netclass'); os.chdir(r'E:\jin\netclass')
c=sqlite3.connect(r'E:\jin\netclass\data\app.db'); c.text_factory=str; cur=c.cursor()
SEC=re.compile(r'[一二三四五六七八九]\s*[、．.]\s*(选择|填空|计算|解答|判断|作图|操作|应用|阅读|实验|简答|综合|分析|探究|写作|口语|听力)')
n=0; ex=[]
for qid,st in cur.execute("select id,stem from questions where pickable=1"):
    m=SEC.search(st or '')
    if m and m.start()>15:
        n+=1
        if len(ex)<6: ex.append((qid, (st or '')[:60].replace('\n',' '), '...', (st or '')[m.start()-20:m.start()+40].replace('\n',' ')))
print('池内串题嫌疑', n)
for e in ex: print(e)

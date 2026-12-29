p=r'E:\jin\netclass\_junk_inc.py'
s=open(p,encoding='utf-8').read()
s=s.replace("p = r'E:\\jin\\netclass\\data\\export\\题干页脚行清理_增量_20261213.csv'", "p = OUT")
s=s.replace("CREATE TABLE IF NOT EXISTS _stem_junk_bak2(qid INTEGER, rid INTEGER, stem TEXT, ts TEXT)", "CREATE TABLE IF NOT EXISTS \"+BAK+\"(qid INTEGER, rid INTEGER, stem TEXT, ts TEXT)".replace('"+BAK+"','%s') % 'BAK')
open(p,'w',encoding='utf-8').write(s)
print('patched')

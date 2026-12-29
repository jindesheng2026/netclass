import re,sys
p=r'E:\jin\netclass\_ansmix_cut.py'
s=open(p,encoding='utf-8').read()
s=s.replace("c.execute('insert into _ansmix_bak(qid,rid,stem,ts) values(?,?,?,?)'", "c.execute('insert into %s(qid,rid,stem,ts) values(?,?,?,?)' % BAK")
s=s.replace("c.execute('select count(*) from _ansmix_bak')", "c.execute('select count(*) from %s' % BAK)")
open(p,'w',encoding='utf-8').write(s)
print('patched')

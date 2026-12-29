import os
p=r'E:\jin\netclass\data\export\行切块吸附_回滚清单_20261213.csv'
print('清单存在', os.path.exists(p), os.path.getsize(p) if os.path.exists(p) else 0)
if os.path.exists(p):
    print(sum(1 for _ in open(p,encoding='utf-8'))-1,'行')

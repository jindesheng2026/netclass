import json, sys, collections, io
sys.stdout.reconfigure(encoding='utf-8')
p = r'E:\jin\netclass\data\unit_catalog.json'
d = json.load(io.open(p, encoding='utf-8'))
eds = collections.Counter(k.split('|')[1] if k.count('|') >= 3 else '?' for k in d)
print('catalog 版本键:', len(eds))
for k, v in eds.most_common(30): print('  %-16s %d' % (k, v))

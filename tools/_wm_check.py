import json, statistics
p = r'E:\jin\netclass\data\backup\题干水印摘标记_20261208_154959.json'
d = json.load(open(p, encoding='utf-8'))
print('条数', len(d))
L = [len(x['new']) for x in d]
print('摘后长度 min %d / 中位 %d / max %d' % (min(L), statistics.median(L), max(L)))
short = [x for x in d if len(x['new']) < 12]
print('摘后 <12 字：%d 条' % len(short))
for x in short[:5]:
    print('  #%d %r' % (x['qid'], x['new']))
print('\n--- 样例前后对比（3 条）')
for x in d[:3]:
    print('#%d\n  old: %r\n  new: %r' % (x['qid'], x['old'][:120], x['new'][:120]))

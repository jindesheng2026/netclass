import collections, pickle
size = pickle.load(open(r'E:\jin\netclass\data\_tpl_size.pkl', 'rb'))
cnt = collections.Counter(size.values())
for hmax in (70, 120, 200, 300):
    n = sum(1 for wh, c in cnt.items() if wh[1] <= hmax and c >= 5)
    imgs = sum(c for wh, c in cnt.items() if wh[1] <= hmax and c >= 5)
    print('高<=%d 且出现>=5 次：%d 组 / %d 张' % (hmax, n, imgs))
big = [(wh, c) for wh, c in cnt.items() if 70 < wh[1] <= 200 and c >= 5]
big.sort(key=lambda x: -x[1])
print('\n70<高<=200 组（前 20）:')
for wh, c in big[:20]:
    print('  %dx%d  %d 张  (w/h=%.1f)' % (wh[0], wh[1], c, wh[0] / wh[1]))
print('总计 %d 组 / %d 张' % (len(big), sum(c for _, c in big)))

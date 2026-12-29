import collections, pickle
size = pickle.load(open(r'E:\jin\netclass\data\_tpl_size.pkl', 'rb'))
cnt = collections.Counter(size.values())
for hmax, ratio in ((70, 2.0), (120, 2.5), (120, 3.0), (160, 3.0), (200, 4.0)):
    g = [(wh, c) for wh, c in cnt.items() if wh[1] <= hmax and c >= 5 and wh[0] / wh[1] >= ratio]
    print('高<=%d 且 w/h>=%.1f 且 cnt>=5：%d 组 / %d 张' % (hmax, ratio, len(g), sum(c for _, c in g)))

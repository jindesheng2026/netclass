# -*- coding: utf-8 -*-
import json
import random

bac = json.load(open(r"E:\jin\netclass\data\_l09_bac.json", encoding='utf-8'))
print('总数', len(bac))
random.seed(7)
for q, o, n in random.sample(bac, 24):
    print('-' * 70)
    print(q)
    print('OLD ...', o[-70:].replace('\n', ' ⏎ '))
    print('NEW ...', n[-70:].replace('\n', ' ⏎ '))

# -*- coding: utf-8 -*-
import json
hit = json.load(open('data\\export\\答案错配_守卫复核_20261215.json', encoding='utf-8'))
print('共 %d 条' % len(hit))
for h in hit[:15]:
    print('  #%-8d 卷%-6d [%-6s] %-12s %s | %s' % (
        h['id'], h['rid'], h['qtype'], repr(h['answer'])[:12], h['why'][:16], h['stem'][:52]))

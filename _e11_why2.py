# -*- coding: utf-8 -*-
import json
hit = json.load(open('data\\export\\答案错配_守卫复核_20261215.json', encoding='utf-8'))
sel = [h for h in hit if h['answer'].strip() in ('错', '对', '√√')]
print('符号类（错/对/√√）%d 条，抽样 8：' % len(sel))
for h in sel[:8]:
    print('  #%-8d 卷%-6d [%-6s] %-6s | %s' % (h['id'], h['rid'], h['qtype'], h['answer'], h['stem'][:70]))

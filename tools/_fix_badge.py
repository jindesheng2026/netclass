# -*- coding: utf-8 -*-
"""q_view.html：答案文件卷的题不再显示绿色「有答案」，改显示「答案留档·不可组卷」"""
import io, os, shutil, time

P = r'E:\jin\netclass\templates\q_view.html'
shutil.copy2(P, r'E:\jin\netclass\data\backup\q_view_%s.html' % time.strftime('%Y%m%d_%H%M%S'))

s = io.open(P, encoding='utf-8').read()
OLD = """        {% if q.has_answer %}<span class="badge green">有答案</span>{% else %}<span class="badge" style="background:#f1f5f9;color:#94a3b8;border:1px solid #e2e8f0">待补答案</span>{% endif %}"""
NEW = """        {% set _anspaper = (q.qf_list or [])|selectattr('flag','equalto','ans_paper')|list %}
        {% if _anspaper %}<span class="badge" style="background:#f1f5f9;color:#94a3b8;border:1px solid #e2e8f0">答案留档·不可组卷</span>
        {% elif q.has_answer %}<span class="badge green">有答案</span>{% else %}<span class="badge" style="background:#f1f5f9;color:#94a3b8;border:1px solid #e2e8f0">待补答案</span>{% endif %}"""
if OLD not in s:
    raise SystemExit('锚点没找到')
s = s.replace(OLD, NEW, 1)
io.open(P, 'w', encoding='utf-8').write(s)
print('q_view.html 已改')

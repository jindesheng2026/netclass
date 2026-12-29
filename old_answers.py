# -*- coding: utf-8 -*-
"""从清空前的备份里把同一份卷的旧答案接回来（按同卷 + 题干前 14 字对齐）"""
import os
import re
import json
import gzip
from normalize import fingerprint as _key

BASE = os.path.dirname(os.path.abspath(__file__))
BACKUP = os.path.join(BASE, 'data', 'backup', '初中数学题库_20261129_pre_rebuild.jsonl.gz')
IMG = re.compile(r'【IMG:[^】]+】')
_CACHE = {'map': None}


def load():
    if _CACHE['map'] is not None:
        return _CACHE['map']
    m = {}
    if not os.path.exists(BACKUP):
        _CACHE['map'] = m
        return m
    with gzip.open(BACKUP, 'rt', encoding='utf-8') as f:
        for line in f:
            try:
                d = json.loads(line)
            except Exception:
                continue
            a = (d.get('answer') or '').strip()
            if not a or not d.get('has_answer'):
                continue
            rid = d.get('resource_id')
            k = _key(d.get('stem'))
            if rid and len(k) >= 8:
                m.setdefault(rid, {}).setdefault(k, a)
    _CACHE['map'] = m
    return m


def fill(rid, qs):
    m = load().get(rid) or {}
    if not m:
        return 0
    n = 0
    for q in qs:
        if (q.get('answer') or '').strip():
            continue
        k = _key(q.get('stem'))
        a = m.get(k)
        if a:
            q['answer'] = a
            n += 1
    return n

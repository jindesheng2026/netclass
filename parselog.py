# -*- coding: utf-8 -*-
"""解析边界日志：每卷一份，记录切出几题、每题依据哪个特征、哪些段落被丢弃
开关：环境变量 PARSER_TRACE=<目录>，未设置时完全不产生开销（trace=None）
"""
import os, json, time

DIR = os.environ.get('PARSER_TRACE') or ''


def enabled():
    return bool(DIR)


class Trace(object):
    def __init__(self, rid, name='', path=''):
        self.rid = rid
        self.name = name or ''
        self.path = path or ''
        self.t0 = time.time()
        self.ans = {'start_line': None, 'total_lines': 0, 'kind': ''}
        self.drops = []
        self.items = []
        self._cur = None
        self.nq = self.nans = 0
        self.status = ''

    def drop(self, idx, line, why):
        self.drops.append({'line': idx, 'why': why, 'text': (line or '').strip()[:70]})

    def ans_start(self, start, total, by='detect_answer_start'):
        self.ans = {'start_line': start, 'total_lines': total,
                    'ratio': round((start or 0) / float(total), 3) if start is not None else 1.0,
                    'kind': '', 'by': by}

    def ans_kind(self, kind):
        if isinstance(self.ans, dict):
            self.ans['kind'] = kind

    def q_begin(self, num, line, text, by):
        self._cur = {'num': num, 'start_line': line, 'head': (text or '').strip()[:70],
                     'by': by, 'nlines': 0}

    def q_end(self, qtype, nopt, has_ans, has_ana, nlines):
        if not self._cur:
            return
        self._cur.update({'qtype': qtype, 'nopt': nopt, 'has_ans': bool(has_ans),
                          'has_ana': bool(has_ana), 'nlines': nlines})
        self.items.append(self._cur)
        self._cur = None

    def end(self, nq, nans, status=''):
        self.nq, self.nans, self.status = nq, nans, status
        if not DIR:
            return
        try:
            os.makedirs(DIR, exist_ok=True)
            rec = {'rid': self.rid, 'name': self.name, 'path': self.path,
                   'nq': nq, 'nans': nans, 'status': status,
                   'ans': self.ans, 'drops': self.drops[:40], 'items': self.items,
                   'elapsed': round(time.time() - self.t0, 2)}
            with open(os.path.join(DIR, '%s.json' % self.rid), 'w', encoding='utf-8') as fh:
                json.dump(rec, fh, ensure_ascii=False, indent=1)
            with open(os.path.join(DIR, '_index.txt'), 'a', encoding='utf-8') as fh:
                fh.write('%s\t%s\t题%d\t答案%d\t答案区@%s\t丢%d段\t%.1fs\t%s\n' % (
                    self.rid, self.name[:40], nq, nans, self.ans.get('start_line'),
                    len(self.drops), rec['elapsed'], status))
        except Exception as e:
            print('[trace] 写日志失败 %s: %s' % (self.rid, e))

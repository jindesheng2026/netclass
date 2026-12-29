# -*- coding: utf-8 -*-
"""单卷解析入库（供带超时的外部调度器调用）
用法: python tools/parse_one.py <rid>
"""
import os, sys, json, time
ROOT = r'E:\jin\netclass'
os.chdir(ROOT); sys.path.insert(0, ROOT)


def main():
    rid = int(sys.argv[1])
    import db, parser, ingest
    t0 = time.time()
    r = dict(db.q1('SELECT * FROM resources WHERE id=?', (rid,)))
    if not r or not os.path.exists(r['path']):
        print(json.dumps({'id': rid, 'status': 'failed', 'msg': '源文件不存在', 'nq': 0}, ensure_ascii=False))
        return
    st, qs, msg, qu = parser.parse_resource(r)
    ingest.save_questions(rid, qs, st, msg, qu or 0, ingest._difficulty(r['name']))
    print(json.dumps({'id': rid, 'status': st, 'nq': len(qs),
                      'nans': sum(1 for q in qs if q.get('has_answer')),
                      'sec': round(time.time() - t0, 1), 'msg': (msg or '')[:120]}, ensure_ascii=False))


if __name__ == '__main__':
    main()

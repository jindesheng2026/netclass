# -*- coding: utf-8 -*-
"""三分类器训练（逻辑回归，numpy）
python tools/_d11_train.py <训练csv> [验证csv]
输出 data/export/D11_model.json
"""
import os, csv, json, sys
import numpy as np
BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(BASE, 'data', 'export')
TR = sys.argv[1] if len(sys.argv) > 1 else os.path.join(OUT, 'D11_大样本特征_20261210.csv')
VA = sys.argv[2] if len(sys.argv) > 2 else os.path.join(OUT, 'D11_特征_20261210.csv')
FEATS = ['q_uniq', 'opt_per1k', 'ans_in', 'ana_in', 'char_per_q', 'short_ratio', 'dup_ratio', 'tail_ratio', 'ans_pos']
LOGF = {'q_uniq', 'opt_per1k', 'ans_in', 'ana_in', 'char_per_q'}


def load(p):
    rows = list(csv.DictReader(open(p, encoding='utf-8-sig')))
    X = np.array([[float(r[f]) for f in FEATS] for r in rows], dtype=float)
    y = np.array([int(r['y']) for r in rows])
    for j, f in enumerate(FEATS):
        if f in LOGF:
            X[:, j] = np.log1p(np.clip(X[:, j], 0, None))
    return X, y, rows


X, y, _ = load(TR)
mu, sd = X.mean(0), X.std(0) + 1e-9
Xs = (X - mu) / sd


def fit(Xtr, ytr, l2=1e-3, it=900, lr=0.5):
    n, d = Xtr.shape
    Xb = np.hstack([np.ones((n, 1)), Xtr])
    w = np.zeros(d + 1)
    for _ in range(it):
        p = 1 / (1 + np.exp(-np.clip(Xb @ w, -30, 30)))
        g = Xb.T @ (p - ytr) / n + l2 * np.r_[0, w[1:]]
        w -= lr * g
    return w


def pred(w, Xte):
    return (1 / (1 + np.exp(-np.clip(np.hstack([np.ones((len(Xte), 1)), Xte]) @ w, -30, 30)))).ravel()


print('训练集 %s：%d 卷（学生 %d / 教师 %d）' % (os.path.basename(TR), len(y), (y == 0).sum(), (y == 1).sum()))
pr = np.zeros(len(y))
for i in range(len(y)):
    tr = [j for j in range(len(y)) if j != i]
    pr[i] = pred(fit(Xs[tr], y[tr]), Xs[i:i + 1])[0]
acc = ((pr >= 0.5) == y).mean()
print('LOO 准确率 %.1f%%' % (acc * 100))
for th in (0.6, 0.7, 0.8):
    cov = np.abs(pr - 0.5) >= (th - 0.5)
    a = ((pr[cov] >= 0.5) == y[cov]).mean() if cov.sum() else 0
    print('  阈值%.1f：覆盖%.0f%% 准确率%.1f%%' % (th, cov.mean() * 100, a * 100))

w = fit(Xs, y)
print('训练集内准确率 %.1f%%' % (((pred(w, Xs) >= 0.5) == y).mean() * 100))

# 外部验证（79 卷问题批次）
if os.path.exists(VA):
    Xv, yv, rv = load(VA)
    pv = pred(w, (Xv - mu) / sd)
    print('\n外部验证 %s：%d 卷，准确率 %.1f%%' % (os.path.basename(VA), len(yv), ((pv >= 0.5) == yv).mean() * 100))
    for th in (0.6, 0.7):
        cov = np.abs(pv - 0.5) >= (th - 0.5)
        a = ((pv[cov] >= 0.5) == yv[cov]).mean() if cov.sum() else 0
        print('  阈值%.1f：覆盖%.0f%% 准确率%.1f%%' % (th, cov.mean() * 100, a * 100))

model = {'feats': FEATS, 'mu': mu.tolist(), 'sd': sd.tolist(), 'w': w.tolist(), 'loo_acc': float(acc),
         'n_train': int(len(y)), 'train_csv': os.path.basename(TR)}
json.dump(model, open(os.path.join(OUT, 'D11_model.json'), 'w'), ensure_ascii=False, indent=1)
print('模型 -> D11_model.json')

"""Tầng nhận dạng học tiếp theo khối: rừng các chuyên gia, trọng số theo từng hoạt động.

Mỗi khối dữ liệu mới (một tuần) huấn luyện thêm một chuyên gia (một rừng ngẫu nhiên nhỏ)
trên khối đó cộng với một bộ đệm mẫu cũ có kích thước cố định. Không huấn luyện lại trên
dữ liệu cũ. Trọng số của mỗi chuyên gia được tính riêng cho từng hoạt động, bằng F1 của
nó trên khối mới nhất (đo trước khi học khối đó) nhân với hệ số suy giảm theo tuổi.
"""

from __future__ import annotations

from dataclasses import dataclass, field

import numpy as np
from sklearn.ensemble import RandomForestClassifier


def f1_cols(Y: np.ndarray, B: np.ndarray) -> np.ndarray:
    tp = (Y * B).sum(0).astype(float)
    d = Y.sum(0) + B.sum(0)
    return np.where(d > 0, 2 * tp / np.maximum(d, 1), 0.0)


def best_thresholds(P: np.ndarray, Y: np.ndarray, default: np.ndarray) -> np.ndarray:
    grid = np.arange(0.1, 0.91, 0.05)
    F = np.array([f1_cols(Y, P >= g) for g in grid])
    th = grid[F.argmax(0)]
    return np.where(Y.sum(0) > 0, th, default)


def causal_smooth(P: np.ndarray, k: int = 5) -> np.ndarray:
    c = np.cumsum(np.vstack([np.zeros((1, P.shape[1])), P]), 0)
    i = np.arange(1, len(P) + 1)
    lo = np.maximum(i - k, 0)
    return (c[i] - c[lo]) / (i - lo)[:, None]


def make_forest(n_trees: int, seed: int) -> RandomForestClassifier:
    return RandomForestClassifier(n_estimators=n_trees, min_samples_leaf=3, max_features="sqrt",
                                  class_weight="balanced_subsample", n_jobs=-1, random_state=seed)


def forest_proba(rf, X, K: int, cols: np.ndarray) -> np.ndarray:
    """Xác suất cho K hoạt động; hoạt động rừng chưa từng học có xác suất 0."""
    P = rf.predict_proba(X)
    P = P if isinstance(P, list) else [P]
    cl = rf.classes_ if isinstance(rf.classes_, list) else [rf.classes_]
    out = np.zeros((len(X), K))
    for p, c, k in zip(P, cl, cols):
        c = list(c)
        if 1 in c:
            out[:, k] = p[:, c.index(1)]
    return out


@dataclass
class BlockForest:
    K: int
    n_trees: int = 50
    max_experts: int = 5
    per_class: int = 400          # số mẫu dương mỗi hoạt động trong bộ đệm
    background: int = 2000        # số mẫu nền trong bộ đệm
    tau: float = 4.0              # hệ số suy giảm theo tuổi (khối)
    replay: bool = True
    class_weighting: bool = True
    seed: int = 0
    experts: list = field(default_factory=list)
    th: np.ndarray | None = None
    buf: tuple | None = None
    blocks: int = 0

    def __post_init__(self):
        self.rng = np.random.default_rng(self.seed)
        self.th = np.full(self.K, 0.5)

    def _each(self, X):
        return [forest_proba(e["rf"], X, self.K, e["cols"]) for e in self.experts]

    def _combine(self, Ps):
        W = np.zeros((len(Ps), self.K))
        for i, e in enumerate(self.experts):
            s = e["score"] if self.class_weighting else np.full(self.K, np.mean(e["score"][e["cols"]]))
            W[i, e["cols"]] = np.maximum(s[e["cols"]], 1e-3) * np.exp(-(self.blocks - e["born"]) / self.tau)
        W /= np.maximum(W.sum(0, keepdims=True), 1e-9)
        return sum(w * P for w, P in zip(W, Ps))

    def predict_proba(self, X):
        return causal_smooth(self._combine(self._each(X)))

    def predict(self, X):
        return (self.predict_proba(X) >= self.th).astype(np.uint8)

    def learn_block(self, X, Y):
        # 1. Đo lại từng chuyên gia trên khối mới, trước khi học khối đó
        if self.experts:
            Ps = [causal_smooth(P) for P in self._each(X)]
            seen = Y.sum(0) > 0
            for e, P in zip(self.experts, Ps):
                f = f1_cols(Y, P >= self.th)
                e["score"] = np.where(seen, 0.5 * e["score"] + 0.5 * f, e["score"])
            new = best_thresholds(causal_smooth(self._combine(self._each(X))), Y, self.th)
            self.th = np.where(seen, 0.5 * self.th + 0.5 * new, self.th)
        # 2. Học chuyên gia mới trên khối mới + bộ đệm
        A, B = X, Y
        if self.replay and self.buf is not None:
            A, B = np.vstack([X, self.buf[0]]), np.vstack([Y, self.buf[1]])
        cols = np.flatnonzero(B.sum(0) > 0)
        rf = make_forest(self.n_trees, self.seed + self.blocks).fit(A, B[:, cols] if len(cols) > 1 else B[:, cols[0]])
        top = np.max([e["score"] for e in self.experts], axis=0) if self.experts else np.ones(self.K)
        self.experts.append({"rf": rf, "cols": cols, "born": self.blocks, "score": np.maximum(top, 0.3)})
        self.blocks += 1
        # 3. Bỏ chuyên gia yếu nhất khi vượt quá giới hạn
        if len(self.experts) > self.max_experts:
            v = [e["score"].mean() * np.exp(-(self.blocks - e["born"]) / self.tau) for e in self.experts[:-1]]
            self.experts.pop(int(np.argmin(v)))
        # 4. Cập nhật bộ đệm: giữ cân bằng giữa các hoạt động
        keep = []
        for k in range(self.K):
            i = np.flatnonzero(B[:, k])
            keep.append(self.rng.choice(i, min(len(i), self.per_class), replace=False))
        i = np.flatnonzero(B.sum(1) == 0)
        keep.append(self.rng.choice(i, min(len(i), self.background), replace=False))
        idx = np.unique(np.concatenate(keep))
        self.buf = (A[idx], B[idx])


class SingleForest:
    """Đối chứng: một rừng duy nhất, huấn luyện trên dữ liệu được đưa vào."""

    def __init__(self, K, n_trees=150, seed=0):
        self.K, self.n, self.seed, self.th = K, n_trees, seed, np.full(K, 0.5)

    def fit(self, X, Y, day):
        # Chọn ngưỡng trên 25% số ngày cuối, rồi huấn luyện lại trên toàn bộ
        u = np.unique(day); cut = u[int(round(len(u) * 0.75)) - 1]
        a, v = day <= cut, day > cut
        if v.any():
            c = np.flatnonzero(Y[a].sum(0) > 0)
            self.th = best_thresholds(causal_smooth(forest_proba(make_forest(self.n // 2, self.seed).fit(X[a], Y[a][:, c]), X[v], self.K, c)), Y[v], self.th)
        self.cols = np.flatnonzero(Y.sum(0) > 0)
        self.rf = make_forest(self.n, self.seed).fit(X, Y[:, self.cols])
        return self

    def predict(self, X):
        return (causal_smooth(forest_proba(self.rf, X, self.K, self.cols)) >= self.th).astype(np.uint8)

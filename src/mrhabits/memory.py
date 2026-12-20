"""Bộ nhớ thói quen: học liên tục thói quen của từng cư dân, mỗi ngày một bước.

Mỗi nút là một thói quen ứng viên của một cặp (cư dân, hoạt động), gồm tâm giờ ``c``,
độ mạnh dài hạn ``sL`` và ngắn hạn ``sS`` (trung bình mũ của "hôm nay có làm không"),
tuổi ``age`` và trạng thái. Sau mỗi ngày, bộ nhớ: (1) ghép lần thực hiện với nút,
(2) cập nhật nút, (3) chèn nút mới, (4) gộp nút trùng, (5) chuyển trạng thái / xóa.
Không lưu lại dữ liệu của các ngày đã qua.
"""

from __future__ import annotations

import math
from dataclasses import dataclass, field

import numpy as np
from scipy.optimize import linear_sum_assignment

CANDIDATE, ACTIVE, DORMANT = "candidate", "active", "dormant"


def cdiff(a: float, b: float) -> float:
    """Chênh lệch có dấu a − b trên vòng 24 giờ, đơn vị giờ."""
    return (a - b + 12.0) % 24.0 - 12.0


@dataclass
class MemoryConfig:
    w: float = 0.5            # bán kính ghép (giờ)
    T_long: float = 14.0      # hằng số thời gian dài hạn (ngày)
    T_short: float = 4.0      # hằng số thời gian ngắn hạn (ngày)
    phi: float = 0.5          # ngưỡng độ mạnh để là thói quen (định nghĩa)
    phi_off: float = 0.2      # dưới ngưỡng này (ngắn hạn) thì chuyển sang ngủ
    eta_min: float = 0.1      # tốc độ học nhỏ nhất của tâm
    min_age: int = 5          # tuổi tối thiểu để được kích hoạt
    del_thr: float = 0.15     # ứng viên yếu hơn ngưỡng thì xóa
    max_sleep: int = 60       # số ngày ngủ tối đa trước khi xóa
    dual: bool = True         # dùng hai hằng số thời gian
    dormant: bool = True      # có trạng thái ngủ
    merge: bool = True        # có gộp nút
    r_merge: float = 1.0      # hai nút gần hơn khoảng này (giờ) thì gộp


@dataclass
class Node:
    c: float
    sL: float = 0.0
    sS: float = 0.0
    age: int = 0
    hits: int = 0
    sleep: int = 0
    state: str = CANDIDATE
    var: float = 0.02         # phương sai giờ bắt đầu (giờ^2)


@dataclass
class HabitMemory:
    cfg: MemoryConfig = field(default_factory=MemoryConfig)
    nodes: dict = field(default_factory=dict)      # (cư dân, hoạt động) -> list[Node]
    log: dict = field(default_factory=lambda: {"insert": 0, "merge": 0, "delete": 0, "sleep": 0, "wake": 0})

    # ----- độ mạnh đã hiệu chỉnh cho nút còn trẻ -----
    def strength(self, n: Node) -> tuple[float, float]:
        zL = 1 - math.exp(-n.age / self.cfg.T_long)
        zS = 1 - math.exp(-n.age / self.cfg.T_short)
        return (n.sL / zL if zL else 0.0), (n.sS / zS if zS else 0.0)

    def update_day(self, episodes: dict) -> None:
        """``episodes``: (cư dân, hoạt động) -> danh sách giờ bắt đầu trong ngày."""
        for key in set(self.nodes) | set(episodes):
            self._update_key(key, sorted(episodes.get(key, [])))

    def _update_key(self, key, hours):
        g = self.cfg
        nodes = self.nodes.setdefault(key, [])
        # 1. Ghép một-một nút với lần thực hiện (thuật toán Hungary)
        hit = {}
        if nodes and hours:
            C = np.array([[abs(cdiff(h, n.c)) for h in hours] for n in nodes])
            for i, j in zip(*linear_sum_assignment(np.where(C <= g.w, C, 1e3))):
                if C[i, j] <= g.w:
                    hit[i] = j
        # 2. Cập nhật độ mạnh, tâm
        aL, aS = math.exp(-1 / g.T_long), math.exp(-1 / g.T_short)
        for i, n in enumerate(nodes):
            y = 1.0 if i in hit else 0.0
            n.age += 1
            n.sL = aL * n.sL + (1 - aL) * y
            n.sS = aS * n.sS + (1 - aS) * y
            if y:
                n.hits += 1
                d = cdiff(hours[hit[i]], n.c)
                eta = max(g.eta_min, 1.0 / n.hits)
                n.c = (n.c + eta * d) % 24.0
                n.var = (1 - eta) * n.var + eta * d * d
        # 3. Chèn nút cho lần thực hiện chưa có nút nào ở gần
        used = set(hit.values())
        for j, h in enumerate(hours):
            if j not in used and all(abs(cdiff(h, n.c)) > g.w for n in nodes):
                nodes.append(Node(c=h, sL=1 - aL, sS=1 - aS, age=1, hits=1))
                self.log["insert"] += 1
        # 4. Gộp hai nút có tâm gần hơn r_merge: giữ nút mạnh hơn
        if g.merge:
            nodes.sort(key=lambda n: (-(n.state == ACTIVE), -n.sL))
            keep = []
            for n in nodes:
                near = next((k for k in keep if abs(cdiff(n.c, k.c)) < g.r_merge
                             and not (k.state == DORMANT) and n.state != DORMANT
                             and self._same(k, n)), None)
                if near is None:
                    keep.append(n)
                else:
                    self.log["merge"] += 1
            nodes[:] = keep
        # 5. Chuyển trạng thái và xóa
        out = []
        for n in nodes:
            SL, SS = self.strength(n)
            if n.state == CANDIDATE:
                up = SL >= g.phi or (g.dual and SS >= g.phi + 0.15)
                if n.age >= g.min_age and up:
                    n.state = ACTIVE
                elif n.age >= g.min_age and max(SL, SS if g.dual else SL) < g.del_thr:
                    self.log["delete"] += 1
                    continue
            elif n.state == ACTIVE:
                off = SS < g.phi_off if g.dual else SL < g.phi - 0.15
                if off:
                    self.log["sleep"] += 1
                    if not g.dormant:
                        self.log["delete"] += 1
                        continue
                    n.state, n.sleep = DORMANT, 0
            else:
                n.sleep += 1
                if SS >= g.phi - 0.1:
                    n.state = ACTIVE
                    self.log["wake"] += 1
                elif n.sleep > g.max_sleep:
                    self.log["delete"] += 1
                    continue
            out.append(n)
        self.nodes[key] = out

    def _same(self, strong: Node, weak: Node) -> bool:
        """Nút yếu chỉ bị gộp nếu ngắn hạn cũng yếu hơn (tránh nuốt thói quen mới hình thành)."""
        return self.strength(weak)[1] <= self.strength(strong)[1]

    def habits(self) -> list[tuple]:
        """Danh sách thói quen đang hoạt động: (cư dân, hoạt động, giờ, độ mạnh)."""
        return [(k[0], k[1], n.c, self.strength(n)[0]) for k, v in self.nodes.items() for n in v if n.state == ACTIVE]

    def size(self) -> int:
        return sum(len(v) for v in self.nodes.values())


@dataclass
class PotentialMemory:
    """Đối chứng theo cơ chế của CASAS/PAM (Rashidi và Cook, 2009), công thức (6) và (7).

    Mỗi thói quen có MỘT giá trị tiềm năng Q: gặp lại thì Q += alpha, mỗi ngày Q -= eps;
    Q về 0 thì xóa. Dùng cùng cách ghép, cập nhật tâm và gộp nút trùng với ``HabitMemory``
    để khác biệt chỉ nằm ở cơ chế nhớ và quên.
    """

    alpha: float = 0.2
    eps: float = 0.1
    theta: float = 0.5
    w: float = 0.5
    eta: float = 0.2
    r_merge: float = 0.5
    nodes: dict = field(default_factory=dict)

    def update_day(self, episodes: dict) -> None:
        for key in set(self.nodes) | set(episodes):
            hours = sorted(episodes.get(key, []))
            nodes = self.nodes.setdefault(key, [])          # phần tử: [tâm, Q]
            used = set()
            if nodes and hours:
                C = np.array([[abs(cdiff(h, n[0])) for h in hours] for n in nodes])
                for i, j in zip(*linear_sum_assignment(np.where(C <= self.w, C, 1e3))):
                    if C[i, j] <= self.w:
                        used.add(j)
                        nodes[i][0] = (nodes[i][0] + self.eta * cdiff(hours[j], nodes[i][0])) % 24
                        nodes[i][1] = min(1.0, nodes[i][1] + self.alpha)
            for n in nodes:
                n[1] -= self.eps
            for j, h in enumerate(hours):
                if j not in used and all(abs(cdiff(h, n[0])) > self.w for n in nodes):
                    nodes.append([h, self.alpha])
            keep: list = []
            for n in sorted(nodes, key=lambda n: -n[1]):
                if n[1] > 0 and all(abs(cdiff(n[0], k[0])) >= self.r_merge for k in keep):
                    keep.append(n)
            self.nodes[key] = keep

    def habits(self) -> list[tuple]:
        return [(k[0], k[1], c, q) for k, v in self.nodes.items() for c, q in v if q >= self.theta]

    def size(self) -> int:
        return sum(len(v) for v in self.nodes.values())

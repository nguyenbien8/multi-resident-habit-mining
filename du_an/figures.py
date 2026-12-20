"""Vẽ sơ đồ thiết kế và biểu đồ kết quả cho báo cáo. Chạy: PYTHONPATH=src python du_an/figures.py"""
import json
import shutil
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch, Circle

ROOT = Path(__file__).resolve().parent.parent
F = ROOT / "du_an" / "figures"
R = ROOT / "results_v2"
NAVY, GREEN, ORANGE, BLUE, GREY = "#263F6C", "#D9EAD3", "#F6B26B", "#CFE0F5", "#8A8D96"
C = {"PHCL": "#263F6C", "Kiểu CASAS/PAM": "#E0662F", "Quét cửa sổ gần nhất": "#1A8F63", "Quét toàn bộ lịch sử": "#8E63B5", "Học một lần": "#9A9DA6"}
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 10, "axes.spines.top": False, "axes.spines.right": False,
                     "axes.grid": True, "grid.color": "#E6E8EC", "axes.axisbelow": True, "savefig.dpi": 220, "savefig.bbox": "tight"})


# Bộ hình cho báo cáo (tham số "bao_cao"): chữ Arial, to hơn, vì hình bị thu nhỏ khi vào trang
BC = "bao_cao" in sys.argv
if BC:
    F = ROOT / "du_an" / "figures_bc"
    plt.rcParams.update({"font.family": ["Arial", "DejaVu Sans"], "mathtext.fontset": "stixsans"})


def save(fig, n):
    F.mkdir(exist_ok=True)
    if n in ("rec", "env", "real"):
        for ax in fig.axes: ax.yaxis.set_major_formatter(lambda v, _: f"{v:.1f}".replace(".", ","))
    if BC:
        for t in fig.findobj(matplotlib.text.Text): t.set_fontsize(t.get_fontsize() * 1.14)
    fig.savefig(F / f"{n}.png"); plt.close(fig)


def canvas(w, h):
    fig, ax = plt.subplots(figsize=(w, h)); ax.set_xlim(0, w * 10); ax.set_ylim(0, h * 10); ax.axis("off"); ax.set_aspect("equal")
    return fig, ax


def box(ax, x, y, w, h, t, fc=GREEN, fs=9, ec="#55585F", ls="-", bold=False, color="#15171D", r=1.2):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle=f"round,pad=0,rounding_size={r}", fc=fc, ec=ec, lw=1.1, ls=ls))
    ax.text(x + w / 2, y + h / 2, t, ha="center", va="center", fontsize=fs, weight="bold" if bold else "normal", color=color, linespacing=1.35)


def arr(ax, a, b, ls="-", c=NAVY, rad=0, lw=1.6):
    ax.add_patch(FancyArrowPatch(a, b, arrowstyle="-|>", mutation_scale=12, lw=lw, ls=ls, color=c, shrinkA=0, shrinkB=0, connectionstyle=f"arc3,rad={rad}"))


def tier(ax, x, y, w, h, t):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0,rounding_size=2", fc="none", ec=NAVY, lw=1.4, ls=(0, (5, 3))))
    ax.text(x + w / 2, y + h + 1.2, t, ha="center", va="bottom", fontsize=10.5, weight="bold", color=NAVY)


def arch():
    fig, ax = canvas(13, 6.2)
    box(ax, 0, 27, 15, 14, "Dòng sự kiện\ntrộn của\nhai cư dân\n$(t_i, s_i)$", fc="white")
    tier(ax, 20, 14, 25, 38, "Tầng 1. Biểu diễn")
    box(ax, 22, 36, 21, 12, "Đồ thị cảm biến\n(học từ chuyển tiếp)")
    box(ax, 22, 18, 21, 12, "Vector đặc trưng $x_i$\n(cửa sổ 20 sự kiện,\ntỉ lệ nhảy xa)")
    arr(ax, (32.5, 36), (32.5, 30))
    tier(ax, 50, 14, 34, 38, "Tầng 2. Nhận dạng học tiếp")
    for i in range(3):
        box(ax, 52 + i * 10.3, 38, 9.3, 10, ["Chuyên gia\ntuần $b$", "Chuyên gia\ntuần $b{+}1$", "…"][i], fc=BLUE, fs=8)
    box(ax, 52, 27, 30, 7, "Kết hợp theo từng hoạt động $w_{bk}$", fc=BLUE)
    box(ax, 52, 17, 30, 7, "Giải mã thành lần thực hiện", fc=BLUE)
    for i in range(3): arr(ax, (56.6 + i * 10.3, 38), (56.6 + i * 10.3, 34), lw=1.1)
    arr(ax, (67, 27), (67, 24))
    tier(ax, 89, 14, 27, 38, "Tầng 3. Bộ nhớ thói quen")
    box(ax, 91, 38, 23, 10, "Nút: giờ $c$, độ mạnh\n$s^L$, $s^S$, trạng thái", fc=ORANGE)
    box(ax, 91, 17, 23, 17, "Ghép → cập nhật\n→ chèn → gộp\n→ ngủ / xóa", fc=ORANGE)
    arr(ax, (99, 34), (99, 38), lw=1.1); arr(ax, (106, 38), (106, 34), lw=1.1)
    box(ax, 120, 24, 10, 20, "Thói\nquen\n$H_d$", fc="white", bold=True, color=NAVY)
    arr(ax, (15, 34), (20, 34)); arr(ax, (45, 24), (50, 24)); arr(ax, (84, 20.5), (89, 20.5)); arr(ax, (116, 34), (120, 34))
    box(ax, 50, 0.5, 34, 7, "Nhãn tuần (đến trễ) + bộ đệm", fc="white", ls="--")
    arr(ax, (67, 7.5), (67, 14), ls="--", c="#C9531D"); ax.text(69, 10.4, "mỗi tuần", fontsize=9, color="#C9531D", va="center")
    box(ax, 89, 0.5, 27, 7, "Trạng thái ngày $d-1$", fc="white", ls="--")
    arr(ax, (102.5, 7.5), (102.5, 14), ls="--", c="#C9531D"); ax.text(104.5, 10.4, "mỗi ngày", fontsize=9, color="#C9531D", va="center")
    save(fig, "arch")


def tier2():
    fig, ax = canvas(13, 5.2)
    box(ax, 0, 30, 17, 12, "Tuần mới\n$(X, Y)$", fc="white", bold=True)
    box(ax, 0, 6, 17, 12, "Bộ đệm phát lại\n400 mẫu / hoạt động\n+ 2.000 mẫu nền", fc=ORANGE, fs=8.5)
    box(ax, 27, 30, 24, 12, "① Đo từng chuyên gia\ntrên tuần mới\n→ $q_{bk}$, ngưỡng $\\theta_k$", fs=8.8)
    box(ax, 27, 6, 24, 12, "② Huấn luyện\nchuyên gia mới\n(50 cây)", fs=8.8)
    tier(ax, 61, 4, 39, 40, "Tập chuyên gia (tối đa 5)")
    ks = ["Thức dậy", "Uống thuốc", "Ăn tối"]
    v = np.array([[.7, .4, .8], [.6, 0, .7], [.8, .5, .6]])
    for j, k in enumerate(ks): ax.text(79.5 + j * 8, 39.5, k, ha="center", fontsize=7.8, color=NAVY)
    for i in range(3):
        y = 29 - i * 11
        box(ax, 63, y, 11.5, 8, ["tuần 1", "tuần 2", "tuần 3"][i], fc=BLUE, fs=8.5)
        for j in range(3):
            ax.add_patch(plt.Rectangle((76 + j * 8, y), 7, 8, fc=plt.cm.Blues(v[i, j] * .75) if v[i, j] else "white", ec="#55585F", lw=.8, hatch=None if v[i, j] else "///"))
            ax.text(79.5 + j * 8, y + 4, f"{v[i, j]:.1f}".replace(".", ",") if v[i, j] else "chưa học", ha="center", va="center", fontsize=8 if v[i, j] else 6.2, color="white" if v[i, j] > .55 else "#15171D")
    box(ax, 110, 17, 20, 14, "③ Kết hợp\ntheo từng\nhoạt động", fs=9)
    arr(ax, (17, 36), (27, 36)); arr(ax, (39, 30), (39, 18)); arr(ax, (17, 12), (27, 12)); arr(ax, (51, 36), (61, 36)); arr(ax, (51, 12), (61, 12)); arr(ax, (100, 24), (110, 24))
    arr(ax, (8.5, 30), (8.5, 18), ls="--", c="#C9531D"); ax.text(10, 24, "④ cập nhật\nbộ đệm", fontsize=8.3, color="#C9531D", va="center")
    save(fig, "tier2")


def state():
    fig, ax = canvas(12.8, 4.6)
    S = {"c": (22, 24, "Ứng viên", "#EDEFF3"), "a": (62, 24, "Hoạt động", ORANGE), "d": (102, 24, "Ngủ", BLUE)}
    for x, y, t, fc in S.values():
        ax.add_patch(Circle((x, y), 8.2, fc=fc, ec="#55585F", lw=1.3)); ax.text(x, y, t, ha="center", va="center", weight="bold", fontsize=10.5)
    arr(ax, (1, 24), (13.6, 24)); ax.text(0, 27, "lần làm mới,\nchưa có nút gần", fontsize=8.3, color=NAVY)
    arr(ax, (30.4, 24), (53.6, 24)); ax.text(42, 25.4, "$A\\geq5$ và\n$\\hat s^L\\geq\\varphi$ hoặc $\\hat s^S\\geq\\varphi+0{,}15$", ha="center", fontsize=8.6, color=NAVY, va="bottom")
    arr(ax, (69, 28.6), (95, 28.6), rad=-.25); ax.text(82, 34, "$\\hat s^S<0{,}2$", ha="center", fontsize=9.5, color=NAVY)
    arr(ax, (95, 19.4), (69, 19.4), rad=-.25); ax.text(82, 12.3, "$\\hat s^S\\geq\\varphi-0{,}1$\n(nhớ lại, không học lại)", ha="center", fontsize=8.8, color="#C9531D", va="center")
    for x, t in ((22, "cả hai độ mạnh < 0,15"), (102, "ngủ quá 60 ngày")):
        arr(ax, (x, 15.8), (x, 6.5), c=GREY); box(ax, x - 6, 1, 12, 5.5, "Xóa", fc="white", fs=9); ax.text(x + 1.5, 11, t, fontsize=8.3, color=GREY, va="center", ha="left")
    ax.text(62, 37.5, "được báo là thói quen hiện tại", ha="center", fontsize=8.8, style="italic"); ax.text(102, 37.5, "giữ nội dung,\nkhông báo", ha="center", fontsize=8.8, style="italic", va="center")
    save(fig, "state")


def problem():
    fig, ax = canvas(12, 3.9)
    rng = np.random.default_rng(5)
    xs = np.sort(rng.uniform(0, 1, 13)); who = rng.integers(0, 2, 13)
    ax.text(20, 34, "Cảm biến ghi: một luồng trộn lẫn", ha="center", weight="bold", color=NAVY)
    ax.plot([2, 38], [19, 19], color="#C9CCD4", lw=2); ax.scatter(3 + xs * 34, [19] * 13, s=70, color=GREY, zorder=3); ax.text(20, 12, "không biết ai, không biết làm gì", ha="center", fontsize=9, color=GREY)
    arr(ax, (41, 19), (51, 19)); ax.text(46, 21, "nhận dạng", ha="center", fontsize=8.5, color=NAVY)
    for y, r, c in ((26, 0, "#2A78D6"), (12, 1, "#E0662F")):
        ax.text(53, y, f"R{r + 1}", weight="bold", color=c, va="center"); ax.plot([57, 79], [y, y], color=c, alpha=.4, lw=2); ax.scatter(57.5 + xs[who == r] * 21, [y] * (who == r).sum(), s=55, color=c, zorder=3)
    arr(ax, (82, 19), (92, 19)); ax.text(87, 21, "học tiếp\nmỗi ngày", ha="center", fontsize=8.5, color=NAVY)
    ax.text(107, 34, "Thói quen của từng người", ha="center", weight="bold", color=NAVY)
    for y, t, c in ((26, "R1 thức dậy ~06:30", "#2A78D6"), (19, "R2 uống thuốc ~07:10", "#E0662F"), (12, "R2 đi ngủ ~20:30", "#E0662F")):
        box(ax, 94, y - 2.6, 25, 5.2, t, fc="white", ec=c, fs=8.8)
    save(fig, "problem")


def envs():
    """Bốn môi trường và đường F1 theo ngày."""
    d = pd.read_csv(R / "env.csv"); D = 21
    fig, ax = plt.subplots(figsize=(8.6, 3.9))
    for k in ("Học một lần", "Quét toàn bộ lịch sử", "Quét cửa sổ gần nhất", "Kiểu CASAS/PAM", "PHCL"):
        m = d[d.method == k].groupby("day")["f1"].mean()
        i0 = 20 if k == "Học một lần" else 4
        ax.plot(m.index[i0:] + 1, m.values[i0:], color=C[k], lw=2.6 if k == "PHCL" else 1.6, label=k, zorder=5 if k == "PHCL" else 3)
    for e, t in enumerate(("MT1: nếp ban đầu", "MT2: R2 đổi giờ thuốc,\nthêm việc mới", "MT3: R1 đi vắng", "MT4: trở lại\nnếp MT1")):
        if e: ax.axvline(e * D + .5, color="#55585F", ls="--", lw=1)
        ax.text(e * D + D / 2 + .5, 1.075, t, ha="center", va="center", fontsize=8.5, color=NAVY)
    ax.set_ylim(.5, 1.03); ax.set_xlim(1, 84); ax.set_xlabel("Ngày"); ax.set_ylabel("F1 của tập thói quen")
    ax.legend(ncol=3, loc="upper center", bbox_to_anchor=(.5, -.17), frameon=False, fontsize=8.8)
    save(fig, "env")


def rec():
    d = pd.concat([pd.read_csv(R / f"rec_{h}.csv") for h in ("cairo", "tulum1", "tulum2")])
    s = {"static": ("Học một lần", "#9A9DA6"), "last": ("Chỉ học tuần mới nhất", "#1A8F63"), "retrain": ("Huấn luyện lại toàn bộ", "#8E63B5"), "rifk": ("PHCL (tầng 2)", NAVY)}
    fig, axs = plt.subplots(1, 3, figsize=(10.5, 3.1), sharey=True, gridspec_kw={"width_ratios": [6, 10, 17]})
    for ax, h, n in zip(axs, ("cairo", "tulum1", "tulum2"), ("Cairo", "Tulum1", "Tulum2")):
        for k, (lab, c) in s.items():
            x = d[(d.home == h) & (d.method == k)]
            ax.plot(x.block + 2, x.macro_f1, color=c, lw=2.4 if k == "rifk" else 1.5, marker="o", ms=3, label=lab)
        ax.set_title(n, fontsize=10, color=NAVY, weight="bold"); ax.set_xlabel("Tuần"); ax.xaxis.set_major_locator(matplotlib.ticker.MaxNLocator(integer=True))
    axs[0].set_ylabel("macro-F1 trên tuần kế tiếp"); fig.legend(*axs[0].get_legend_handles_labels(), ncol=4, loc="upper center", bbox_to_anchor=(.5, -.02), frameon=False, fontsize=9)
    save(fig, "rec")


def real():
    d = pd.read_csv(R / "real.csv"); d = d[d.source == "nhãn thật"]
    ms = ["Học một lần", "Quét toàn bộ lịch sử", "Quét cửa sổ gần nhất", "Kiểu CASAS/PAM", "PHCL"]
    fig, ax = plt.subplots(figsize=(8.4, 3.3)); w = .16
    for j, m in enumerate(ms):
        v = [d[(d.home == h) & (d.method == m)].F1.item() for h in ("cairo", "tulum1", "tulum2")]; v.append(np.mean(v))
        b = ax.bar(np.arange(4) + (j - 2) * w, v, w * .92, color=C[m], label=m)
        for r, x in zip(b, v): ax.text(r.get_x() + r.get_width() / 2, x + .008, f"{x:.2f}".replace(".", ","), ha="center", fontsize=7)
    ax.set_xticks(range(4), ["Cairo", "Tulum1", "Tulum2", "Trung bình"]); ax.set_ylabel("F1 dự báo ngày kế tiếp"); ax.grid(axis="x", visible=False)
    ax.legend(ncol=3, loc="upper center", bbox_to_anchor=(.5, -.1), frameon=False, fontsize=8.8)
    save(fig, "real")


def topology():
    """Đồ thị cảm biến Cairo học từ 14 ngày đầu."""
    import networkx as nx
    from mrhabits.io import load_home, motion_on
    from mrhabits.topology import build_topology
    H = load_home("cairo"); mo = motion_on(H.events)
    t = build_topology(mo[mo["day"].isin(H.days[:14])].reset_index(drop=True))
    G = nx.Graph(); G.add_nodes_from(t.sensors)
    G.add_edges_from((a, t.sensors[j]) for i, a in enumerate(t.sensors) for j in range(i) if t.adjacency[i, j])
    pos = nx.kamada_kawai_layout(G); fig, ax = plt.subplots(figsize=(7.2, 4.2)); ax.axis("off")
    nx.draw_networkx_edges(G, pos, ax=ax, edge_color="#B9BDC7", width=1)
    cs = ["#2A78D6", "#E0662F", "#1A8F63", "#8E63B5", "#B7950B", "#263F6C", "#0E7490"]
    for z in range(t.n_zones):
        nx.draw_networkx_nodes(G, pos, nodelist=[s for s in t.sensors if t.zone[s] == z], ax=ax, node_size=330, node_color=cs[z], label=f"Vùng {z + 1}")
    nx.draw_networkx_labels(G, pos, {s: s[1:].lstrip("0") for s in t.sensors}, ax=ax, font_size=8, font_color="white", font_weight="bold")
    ax.legend(ncol=6, loc="lower center", bbox_to_anchor=(.5, -.1), fontsize=8.5, markerscale=.6, frameon=False)
    save(fig, "topology")


def hours():
    """Giờ bắt đầu của các hoạt động có nhãn ở Cairo."""
    from mrhabits.habits import hour_of
    from mrhabits.io import load_home
    ep = load_home("cairo").episodes; h = hour_of(ep["start"])
    L = [("R1_Wake", "R1 thức dậy"), ("R2_Wake", "R2 thức dậy"), ("R2_Take_Medicine", "R2 uống thuốc"), ("Breakfast", "Ăn sáng"), ("Leave_Home", "Rời nhà"), ("R1_Work", "R1 làm việc"), ("Lunch", "Ăn trưa"), ("Laundry", "Giặt đồ"), ("Dinner", "Ăn tối"), ("R2_Sleep", "R2 đi ngủ"), ("R1_Sleep", "R1 đi ngủ"), ("Bed_to_Toilet", "Đi vệ sinh đêm"), ("Night_Wandering", "Đi lại ban đêm")]
    col = {"R1": "#2A78D6", "R2": "#E0662F"}; fig, ax = plt.subplots(figsize=(7.2, 4.6)); rng = np.random.default_rng(0)
    ax.axvspan(6, 9.5, color="#FFF3D6", zorder=0)
    for i, (a, t) in enumerate(L):
        x = np.asarray(h[ep["activity"] == a], float); ax.scatter(x, i + rng.uniform(-.22, .22, len(x)), s=13, color=col.get(a[:2], "#8A8D96"), alpha=.65, lw=0)
    for k, c in (("Gắn với R1", "#2A78D6"), ("Gắn với R2", "#E0662F"), ("Không ghi người", "#8A8D96")): ax.scatter([], [], s=26, color=c, label=k)
    ax.set_yticks(range(len(L)), [t for _, t in L], fontsize=11); ax.invert_yaxis(); ax.set_xlim(0, 24); ax.set_xticks(range(0, 25, 3)); ax.set_xlabel("Giờ bắt đầu", fontsize=11); ax.tick_params(axis="x", labelsize=11)
    ax.legend(ncol=3, loc="lower center", bbox_to_anchor=(.45, 1), frameon=False, fontsize=10.5); save(fig, "hours")


def timeline():
    """Các nút của bộ nhớ theo thời gian trên nhãn thật nhà Cairo, cặp của R2."""
    from mrhabits.habit_stream import daily_stream
    from mrhabits.io import load_home
    from mrhabits.memory import HabitMemory, MemoryConfig
    best = json.loads((R / "habit_summary.json").read_text(encoding="utf-8"))["selected"]["mem"]
    H = load_home("cairo"); st = daily_stream(H.episodes, H.days); m = HabitMemory(MemoryConfig(**best))
    col = {"Wake": "#2A78D6", "Take_Medicine": "#E0662F", "Sleep": "#8E63B5"}; nm = {"Wake": "thức dậy", "Take_Medicine": "uống thuốc", "Sleep": "đi ngủ"}
    P = {k: [] for k in col}; E = {k: [] for k in col}
    for i, g in enumerate(st):
        m.update_day(g)
        for (r, a), v in g.items():
            k = a.replace("R2_", "")
            if r == "R2" and k in col: E[k] += [(i + 1, h) for h in v]
        for (r, a), v in m.nodes.items():
            k = a.replace("R2_", "")
            if r == "R2" and k in col: P[k] += [(i + 1, n.c, n.state) for n in v]
    fig, axs = plt.subplots(2, 1, figsize=(8.6, 5.0), sharex=True, gridspec_kw={"height_ratios": [1.35, 1]})
    for k in col:
        ax = axs[1] if k == "Sleep" else axs[0]
        e = np.array(E[k]); ax.scatter(e[:, 0], e[:, 1], s=9, color=col[k], alpha=.35, lw=0)
        for s, mk, sz, al in (("active", "s", 15, 1), ("dormant", "x", 13, .8)):
            q = np.array([(a, b) for a, b, c in P[k] if c == s])
            if len(q): ax.scatter(q[:, 0], q[:, 1], s=sz, marker=mk, color=col[k], alpha=al, lw=.9 if mk == "x" else 0, label=f"{nm[k]} ({'hoạt động' if s == 'active' else 'ngủ'})")
    axs[0].set_ylim(10.5, 5); axs[1].set_ylim(23, 19); axs[0].set_ylabel("Giờ"); axs[1].set_ylabel("Giờ"); axs[1].set_xlabel("Ngày")
    axs[0].legend(fontsize=8, ncol=4, loc="lower center", bbox_to_anchor=(.5, 1.0), frameon=False); axs[1].legend(fontsize=8, ncol=2, loc="lower right", framealpha=.9)
    save(fig, "timeline")


if __name__ == "__main__":
    import sys
    sys.stdout.reconfigure(encoding="utf-8")
    F.mkdir(exist_ok=True)
    shutil.copy(ROOT / "thesis/figures/uet_logo.png", F / "uet_logo.png")
    for f in (arch, tier2, state, problem, envs, rec, real, hours, topology, timeline):
        try:
            f(); print("xong", f.__name__)
        except Exception as e:
            print("LỖI", f.__name__, repr(e))

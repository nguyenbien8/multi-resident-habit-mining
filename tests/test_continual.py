"""Kiểm thử hai vòng học tiếp của PHCL: bộ nhớ thói quen và tập chuyên gia theo tuần."""
import numpy as np

from mrhabits.incremental import BlockForest, best_thresholds, causal_smooth, f1_cols
from mrhabits.memory import ACTIVE, DORMANT, HabitMemory, MemoryConfig, PotentialMemory, cdiff

K = ("R2", "R2_Take_Medicine")
CFG = dict(T_long=21, T_short=5, eta_min=0.1, phi=0.4, r_merge=0.5)


def feed(m, hour, days):
    for _ in range(days):
        m.update_day({K: [] if hour is None else [hour]})


def test_cdiff_wraps_midnight():
    assert np.isclose(cdiff(0.25, 23.75), 0.5) and np.isclose(cdiff(23.75, 0.25), -0.5)


def test_habit_needs_min_age():
    m = HabitMemory(MemoryConfig(**CFG))
    feed(m, 7.0, 4)
    assert m.habits() == []
    feed(m, 7.0, 1)
    assert len(m.habits()) == 1 and abs(m.habits()[0][2] - 7.0) < 1e-9


def test_sleep_keeps_node_and_recall_is_faster_than_learning():
    m = HabitMemory(MemoryConfig(**CFG))
    feed(m, 7.0, 20)
    feed(m, None, 12)
    assert m.habits() == [] and m.nodes[K][0].state == DORMANT
    d = 0
    while not m.habits():
        feed(m, 7.0, 1); d += 1
    assert d < 5 and m.log["insert"] == 1


def test_without_dormant_state_the_node_is_deleted():
    m = HabitMemory(MemoryConfig(dormant=False, **CFG))
    feed(m, 7.0, 20)
    feed(m, None, 12)
    assert m.size() == 0


def test_moved_habit_creates_new_node_and_keeps_old():
    m = HabitMemory(MemoryConfig(**CFG))
    feed(m, 7.0, 20)
    feed(m, 9.0, 12)
    st = {round(n.c): n.state for n in m.nodes[K]}
    assert st == {7: DORMANT, 9: ACTIVE}


def test_dormant_node_is_deleted_after_max_sleep():
    m = HabitMemory(MemoryConfig(max_sleep=10, **CFG))
    feed(m, 7.0, 20)
    feed(m, None, 30)
    assert m.size() == 0


def test_two_residents_do_not_share_nodes():
    m = HabitMemory(MemoryConfig(**CFG))
    for _ in range(10):
        m.update_day({("R1", "R1_Wake"): [6.5], ("R2", "R2_Wake"): [6.6]})
    assert {h[0] for h in m.habits()} == {"R1", "R2"}


def test_potential_memory_forgets_completely():
    m = PotentialMemory(alpha=0.3, eps=0.1)
    feed(m, 7.0, 10)
    assert len(m.habits()) == 1
    feed(m, None, 12)
    assert m.size() == 0


def test_causal_smooth_uses_only_the_past():
    P = np.zeros((10, 1)); P[6:] = 1
    s = causal_smooth(P, 5)
    assert (s[:6] == 0).all() and np.isclose(s[6, 0], 0.2) and np.isclose(s[-1, 0], 0.8)


def test_thresholds_fall_back_for_absent_activity():
    P = np.array([[0.2, 0.9], [0.8, 0.9]]); Y = np.array([[0, 0], [1, 0]])
    th = best_thresholds(P, Y, np.array([0.5, 0.33]))
    assert 0.2 < th[0] <= 0.8 and th[1] == 0.33


def block(rng, k, n=300):
    """Khối chỉ chứa hoạt động k (0 hoặc 1) và mẫu nền."""
    X = rng.normal(size=(n, 4)); Y = np.zeros((n, 2), np.uint8)
    Y[: n // 2, k] = 1; X[: n // 2, k] += 6
    return X, Y


def test_experts_and_buffer_are_bounded_and_old_activity_is_kept():
    rng = np.random.default_rng(0)
    m = BlockForest(2, n_trees=10, max_experts=3, per_class=40, background=50)
    m.learn_block(*block(rng, 0))
    for _ in range(5):
        m.learn_block(*block(rng, 1))
    assert len(m.experts) == 3 and len(m.buf[0]) <= 2 * 40 + 50
    X, Y = block(rng, 0)                       # hoạt động 0 vắng mặt 5 khối vẫn nhận ra
    assert f1_cols(Y, m.predict(X))[0] > 0.8


def test_expert_without_activity_has_no_vote():
    rng = np.random.default_rng(0)
    m = BlockForest(2, n_trees=10, replay=False)
    m.learn_block(*block(rng, 0)); m.learn_block(*block(rng, 1))
    assert list(m.experts[0]["cols"]) == [0] and list(m.experts[1]["cols"]) == [1]
    X, _ = block(rng, 0)
    assert np.allclose(m._combine(m._each(X))[:, 0], m._each(X)[0][:, 0])

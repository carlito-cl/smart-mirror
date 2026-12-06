import numpy as np
import pytest
from handmouse.gestures import Config, GestureEngine
from handmouse.sinks import FakeSink

DT = 1 / 30


def make_hand(pinch=None, ratio=0.05, dx=0.0, dy=0.0):
    """21x2 normalized landmarks. Palm size (wrist->lm9) = 0.2.
    pinch: None (thumb far away), 'left' (thumb near index tip), 'right' (thumb near middle tip).
    ratio: thumb-to-fingertip distance / palm size when pinching."""
    lm = np.zeros((21, 2))
    lm[0] = (0.50, 0.80)    # wrist
    lm[5] = (0.45, 0.60)
    lm[9] = (0.50, 0.60)
    lm[13] = (0.55, 0.60)
    lm[17] = (0.60, 0.62)
    lm[8] = (0.40, 0.40)    # index tip
    lm[12] = (0.50, 0.38)   # middle tip
    lm[4] = (0.20, 0.55)    # thumb tip, open
    if pinch == "left":
        lm[4] = (0.40 - ratio * 0.2, 0.40)
    elif pinch == "right":
        lm[4] = (0.50 + ratio * 0.2, 0.38)
    return lm + np.array([dx, dy])


def cfg(**kw):
    base = dict(rect=(0.0, 0.0, 1.0, 1.0), tau_s=0.001, deadzone=0.0, acquire_frames=3)
    base.update(kw)
    return Config(**base)


def feed(eng, hand, n, t, score=0.9):
    for _ in range(n):
        eng.update(t, hand, score)
        t += DT
    return t


def make(**kw):
    sink = FakeSink()
    return GestureEngine(cfg(**kw), sink), sink


def test_no_move_before_acquired():
    eng, sink = make()
    feed(eng, make_hand(), 2, 0.0)
    assert sink.last_move() is None


def test_open_hand_moves_to_palm_center():
    eng, sink = make(mirror=False)
    feed(eng, make_hand(), 10, 0.0)
    x, y = sink.last_move()
    assert x == pytest.approx(0.52, abs=0.01)   # mean x of lms 0,5,9,13,17
    assert y == pytest.approx(0.644, abs=0.01)  # mean y


def test_mirror_flips_x():
    a, sa = make(mirror=False)
    b, sb = make(mirror=True)
    feed(a, make_hand(), 10, 0.0)
    feed(b, make_hand(), 10, 0.0)
    assert sa.last_move()[0] + sb.last_move()[0] == pytest.approx(1.0, abs=1e-3)


def test_clamps_to_screen():
    eng, sink = make(mirror=False)
    feed(eng, make_hand(dx=-0.9, dy=-0.9), 10, 0.0)
    assert sink.last_move() == (0.0, 0.0)
    eng2, sink2 = make(mirror=False)
    feed(eng2, make_hand(dx=0.9, dy=0.9), 10, 0.0)
    assert sink2.last_move() == (1.0, 1.0)


def test_tracking_rect_scales_motion():
    eng, sink = make(mirror=False, rect=(0.25, 0.25, 0.75, 0.75))
    feed(eng, make_hand(), 10, 0.0)   # palm x 0.52 -> (0.52-0.25)/0.5 = 0.54
    assert sink.last_move()[0] == pytest.approx(0.54, abs=0.01)


def test_left_pinch_hold_gives_exactly_one_down_then_up():
    eng, sink = make()
    t = feed(eng, make_hand(), 5, 0.0)
    t = feed(eng, make_hand("left"), 30, t)
    assert sink.buttons() == [("left", True)]
    t = feed(eng, make_hand(), 5, t)
    assert sink.buttons() == [("left", True), ("left", False)]


def test_right_pinch():
    eng, sink = make()
    t = feed(eng, make_hand(), 5, 0.0)
    t = feed(eng, make_hand("right"), 10, t)
    t = feed(eng, make_hand(), 5, t)
    assert sink.buttons() == [("right", True), ("right", False)]


def test_second_pinch_gives_second_click():
    eng, sink = make()
    t = feed(eng, make_hand(), 5, 0.0)
    for _ in range(2):
        t = feed(eng, make_hand("left"), 10, t)
        t = feed(eng, make_hand(), 5, t)
    assert sink.buttons().count(("left", True)) == 2


def test_pinch_shorter_than_confirm_does_not_click():
    eng, sink = make(confirm_s=0.08)
    t = feed(eng, make_hand(), 5, 0.0)
    t = feed(eng, make_hand("left"), 1, t)   # 33 ms < 50 ms
    t = feed(eng, make_hand(), 5, t)
    assert sink.buttons() == []


def test_hysteresis_keeps_button_held_between_thresholds():
    eng, sink = make()   # down 0.40, up 0.70
    t = feed(eng, make_hand(), 5, 0.0)
    t = feed(eng, make_hand("left", ratio=0.05), 5, t)
    t = feed(eng, make_hand("left", ratio=0.55), 10, t)   # between down (0.40) and up (0.70)
    assert sink.buttons() == [("left", True)]
    t = feed(eng, make_hand("left", ratio=0.90), 3, t)    # above 0.70
    assert sink.buttons() == [("left", True), ("left", False)]


def test_short_dropout_keeps_button_held():
    eng, sink = make(lost_grace_s=0.15)
    t = feed(eng, make_hand("left"), 10, 0.0)
    for _ in range(2):                       # 66 ms of nothing
        eng.update(t, None, 0.0)
        t += DT
    t = feed(eng, make_hand("left"), 5, t)
    assert sink.buttons() == [("left", True)]


def test_long_dropout_releases_button():
    eng, sink = make(lost_grace_s=0.15)
    t = feed(eng, make_hand("left"), 10, 0.0)
    for _ in range(8):                       # 264 ms
        eng.update(t, None, 0.0)
        t += DT
    assert sink.buttons() == [("left", True), ("left", False)]


def test_low_confidence_counts_as_lost():
    eng, sink = make(lost_grace_s=0.15)
    t = feed(eng, make_hand("left"), 10, 0.0)
    t = feed(eng, make_hand("left"), 8, t, score=0.1)
    assert sink.buttons() == [("left", True), ("left", False)]


def test_release_all_is_idempotent():
    eng, sink = make()
    feed(eng, make_hand("left"), 10, 0.0)
    eng.release_all()
    eng.release_all()
    assert sink.buttons() == [("left", True), ("left", False)]


def test_both_pinched_smaller_distance_wins_and_other_ignored():
    eng, sink = make()
    hand = make_hand("left", ratio=0.05)
    hand[12] = hand[4] + np.array([0.02, 0.0])   # middle tip also near thumb, but farther than index
    t = feed(eng, hand, 10, 0.0)
    assert sink.buttons() == [("left", True)]


def test_deliberate_right_pinch_clicks_at_measured_ratio():
    # measured on the real camera: deliberate right pinches read 0.17-0.29
    eng, sink = make()
    t = feed(eng, make_hand(), 5, 0.0)
    t = feed(eng, make_hand("right", ratio=0.25), 10, t)
    t = feed(eng, make_hand(), 5, t)
    assert sink.buttons() == [("right", True), ("right", False)]


def test_relaxed_middle_finger_near_thumb_is_not_a_right_click():
    # measured on the real camera: a relaxed hand drifts to 0.4-0.7 on the right ratio
    eng, sink = make()
    t = feed(eng, make_hand(), 5, 0.0)
    t = feed(eng, make_hand("right", ratio=0.5), 20, t)
    assert sink.buttons() == []


def test_pinch_must_be_stable_before_it_counts():
    # a 2-frame pass through the pinch zone (thumb sweeping past) must not click
    eng, sink = make()
    t = feed(eng, make_hand(), 5, 0.0)
    t = feed(eng, make_hand("right", ratio=0.25), 2, t)
    t = feed(eng, make_hand(), 5, t)
    assert sink.buttons() == []


def test_half_closed_left_pinch_is_not_a_right_click():
    eng, sink = make()
    hand = make_hand()
    hand[4] = (0.46, 0.47)    # thumb: ratio ~0.46 to index tip, ~0.49 to middle tip
    feed(eng, hand, 15, 0.0)
    assert sink.buttons() == []


def test_logging_sink_prints_button_events_only():
    from handmouse.sinks import LoggingSink
    lines = []
    inner = FakeSink()
    s = LoggingSink(inner, log=lines.append)
    s.move(0.1, 0.2)
    s.button("left", True)
    s.button("left", False)
    assert len(lines) == 2 and "left DOWN" in lines[0] and "left UP" in lines[1]
    assert inner.buttons() == [("left", True), ("left", False)]


def test_shallow_right_pinch_clicks():
    # measured: real right pinches often only reach 0.30-0.38 on the thumb-middle ratio
    eng, sink = make()
    t = feed(eng, make_hand(), 5, 0.0)
    t = feed(eng, make_hand("right", ratio=0.35), 10, t)
    t = feed(eng, make_hand(), 5, t)
    assert sink.buttons() == [("right", True), ("right", False)]


def test_relaxed_hand_is_never_a_right_click():
    # a relaxed hand has the thumb-middle ratio larger than thumb-index (R ~ L + 0.35)
    eng, sink = make()
    hand = make_hand()
    hand[4] = (0.44, 0.50)    # thumb resting near index side
    feed(eng, hand, 30, 0.0)
    assert sink.buttons() == []

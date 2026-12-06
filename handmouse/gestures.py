import math
from dataclasses import dataclass

PALM_IDS = (0, 5, 9, 13, 17)
THUMB_TIP, INDEX_TIP, MIDDLE_TIP, WRIST, MIDDLE_MCP = 4, 8, 12, 0, 9


@dataclass
class Config:
    mirror: bool = True                      # selfie-style: moving hand right moves cursor right
    rect: tuple = (0.2, 0.15, 0.8, 0.75)     # x0,y0,x1,y1 of camera frame (normalized) mapped to the screen
    min_score: float = 0.7
    tau_s: float = 0.06                      # smoothing time constant; smaller = snappier
    deadzone: float = 0.002                  # ignore moves smaller than this (fraction of screen)
    acquire_frames: int = 3                  # valid frames required before the hand takes control
    pinch_down: float = 0.40                 # left (thumb+index) pinch starts below this ratio
    pinch_down_right: float = 0.38           # right (thumb+middle) pinch starts below this ratio (deep right pinches read 0.1-0.3, shallow ones 0.3-0.4; a relaxed hand is rarely below 0.36)
    pinch_up: float = 0.70                   # a held pinch ends above this ratio
    right_margin: float = 0.0                # right click needs thumb-index ratio at least this much larger than thumb-middle,
                                             # so a half-closed left pinch is not mistaken for a right pinch
    confirm_s: float = 0.08
    lost_grace_s: float = 0.15


def _dist(a, b):
    return math.hypot(a[0] - b[0], a[1] - b[1])


class GestureEngine:
    def __init__(self, cfg, sink):
        self.cfg, self.sink = cfg, sink
        self._held = None
        self._reset()

    def _reset(self):
        self._run = 0
        self._pos = None
        self._emitted = None
        self._last_t = None
        self._last_seen = None
        self._cand = None
        self._cand_since = None

    def release_all(self):
        if self._held is not None:
            self.sink.button(self._held, False)
            self._held = None
        self._cand = None

    def update(self, t, lm, score):
        """lm: 21x2+ array of landmarks normalized 0..1 over the camera frame, or None.
        t: seconds (monotonic)."""
        c = self.cfg
        if lm is None or score < c.min_score:
            if self._last_seen is None or t - self._last_seen > c.lost_grace_s:
                self.release_all()
                self._reset()
            return
        self._last_seen = t
        self._run += 1
        if self._run < c.acquire_frames:
            return
        self._move(t, lm)
        self._pinch(t, lm)
        self._last_t = t

    def _move(self, t, lm):
        c = self.cfg
        x = sum(lm[i][0] for i in PALM_IDS) / len(PALM_IDS)
        y = sum(lm[i][1] for i in PALM_IDS) / len(PALM_IDS)
        if c.mirror:
            x = 1.0 - x
            x0, y0, x1, y1 = 1.0 - c.rect[2], c.rect[1], 1.0 - c.rect[0], c.rect[3]
        else:
            x0, y0, x1, y1 = c.rect
        tx = min(1.0, max(0.0, (x - x0) / (x1 - x0)))
        ty = min(1.0, max(0.0, (y - y0) / (y1 - y0)))
        if self._pos is None:
            self._pos = (tx, ty)
        else:
            dt = max(1e-3, t - self._last_t) if self._last_t is not None else 1 / 30
            a = 1.0 - math.exp(-dt / c.tau_s)
            self._pos = (self._pos[0] + a * (tx - self._pos[0]),
                         self._pos[1] + a * (ty - self._pos[1]))
        if (self._emitted is None or _dist(self._pos, self._emitted) >= c.deadzone
                or self._pos in ((0.0, 0.0), (1.0, 1.0))):
            self._emitted = self._pos
            self.sink.move(*self._pos)

    def _pinch(self, t, lm):
        c = self.cfg
        palm = _dist(lm[WRIST], lm[MIDDLE_MCP])
        if palm < 1e-6:
            return
        dl = _dist(lm[THUMB_TIP], lm[INDEX_TIP]) / palm
        dr = _dist(lm[THUMB_TIP], lm[MIDDLE_TIP]) / palm
        if self._held is not None:
            d = dl if self._held == "left" else dr
            if d > c.pinch_up:
                self.release_all()
            return
        left_ok = dl < c.pinch_down
        right_ok = dr < c.pinch_down_right and (dl - dr) >= c.right_margin
        cand = None
        if left_ok and right_ok:
            cand = "left" if dl <= dr else "right"
        elif left_ok:
            cand = "left"
        elif right_ok:
            cand = "right"
        if cand != self._cand:
            self._cand, self._cand_since = cand, t
        elif cand is not None and t - self._cand_since >= c.confirm_s:
            self.sink.button(cand, True)
            self._held = cand
            self._cand = None

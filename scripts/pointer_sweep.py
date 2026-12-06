"""Manual check: sweep the real pointer left->right across the middle of the screen.
Optional: pass --click to left-click once at the centre afterwards."""
import sys
import time

from handmouse.sinks import WaylandSink

s = WaylandSink()
for i in range(21):
    s.move(i / 20, 0.5)
    time.sleep(0.1)
s.move(0.5, 0.5)
if "--click" in sys.argv:
    time.sleep(0.3)
    s.button("left", True)
    s.button("left", False)
s.close()
print("done")

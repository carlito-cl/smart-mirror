from typing import Protocol


class MouseSink(Protocol):
    def move(self, nx: float, ny: float) -> None: ...    # nx, ny in 0..1 over the whole screen
    def button(self, name: str, down: bool) -> None: ...  # name: "left" | "right"


class FakeSink:
    """Records events; used by tests so nothing touches the real pointer."""

    def __init__(self):
        self.events = []

    def move(self, nx, ny):
        self.events.append(("move", nx, ny))

    def button(self, name, down):
        self.events.append(("button", name, down))

    def buttons(self):
        return [(e[1], e[2]) for e in self.events if e[0] == "button"]

    def last_move(self):
        m = [e for e in self.events if e[0] == "move"]
        return (m[-1][1], m[-1][2]) if m else None


class WaylandSink:
    """Moves the real pointer through the compositor's zwlr_virtual_pointer protocol.
    No root needed. Coordinates are sent normalized, so screen resolution is irrelevant."""

    BTN = {"left": 0x110, "right": 0x111, "middle": 0x112}   # linux/input-event-codes.h
    EXTENT = 65535

    def __init__(self):
        from pywayland.client import Display
        from pywayland.protocol.wayland import WlSeat
        from handmouse.protocol.wlr_virtual_pointer_unstable_v1 import ZwlrVirtualPointerManagerV1

        self.display = Display()
        self.display.connect()
        self.seat = self.mgr = None
        reg = self.display.get_registry()

        def on_global(reg, name, iface, ver):
            if iface == "wl_seat" and self.seat is None:
                self.seat = reg.bind(name, WlSeat, min(ver, 7))
            elif iface == "zwlr_virtual_pointer_manager_v1":
                self.mgr = reg.bind(name, ZwlrVirtualPointerManagerV1, 1)

        reg.dispatcher["global"] = on_global
        self.display.roundtrip()
        if self.mgr is None or self.seat is None:
            raise RuntimeError("compositor does not expose zwlr_virtual_pointer_manager_v1 / wl_seat")
        self.ptr = self.mgr.create_virtual_pointer(self.seat)
        self.display.roundtrip()

    @staticmethod
    def _ms():
        import time
        return int(time.monotonic() * 1000) & 0xFFFFFFFF

    def move(self, nx, ny):
        self.ptr.motion_absolute(self._ms(), int(nx * self.EXTENT), int(ny * self.EXTENT),
                                 self.EXTENT, self.EXTENT)
        self.ptr.frame()
        self.display.flush()

    def button(self, name, down):
        self.ptr.button(self._ms(), self.BTN[name], 1 if down else 0)
        self.ptr.frame()
        self.display.flush()

    def close(self):
        self.display.disconnect()


class LoggingSink:
    """Wraps another sink and prints every button press/release (not moves) with a timestamp."""

    def __init__(self, inner, log=print):
        self.inner, self.log = inner, log

    def move(self, nx, ny):
        self.inner.move(nx, ny)

    def button(self, name, down):
        import time
        self.log("[CLICK] %s %s %.3f" % (name, "DOWN" if down else "UP", time.monotonic()))
        self.inner.button(name, down)

    def close(self):
        self.inner.close()

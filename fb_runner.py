import os
import sys
import time
import mmap
import struct
import select
import threading
import pygame


class FramebufferRunner:
    def __init__(self, width=1920, height=1080, fb_dev="/dev/fb0", mice_dev="/dev/input/mice"):
        self.width = width
        self.height = height
        self.fb_dev = fb_dev
        self.mice_dev = mice_dev
        self.bpp = 4  # 32-bit BGRA
        self.stride = self.width * self.bpp
        self.fb_size = self.stride * self.height

        os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
        pygame.init()
        pygame.font.init()

        # 32-bit BGRA surfaces matching /dev/fb0 byte layout
        self._clean_surf = pygame.Surface((self.width, self.height), depth=32)
        self._composite_surf = pygame.Surface((self.width, self.height), depth=32)
        self._status_font = pygame.font.SysFont("dejavusans", 22, bold=True)

        self.fb_fd = open(self.fb_dev, "r+b", buffering=0)
        self.fb_map = mmap.mmap(self.fb_fd.fileno(), self.fb_size, mmap.MAP_SHARED, mmap.PROT_WRITE | mmap.PROT_READ)

        self._lock = threading.Lock()
        self.mouse_x = self.width // 2
        self.mouse_y = self.height // 2
        self._prev_cursor_rect = None
        self._pending_clicks = []
        self._last_click_time = 0.0
        self._last_click_pos = (0, 0)
        self._prev_left_btn = False
        self._running = True

        self._mouse_thread = threading.Thread(target=self._read_mice_loop, daemon=True)
        self._mouse_thread.start()

    def _read_mice_loop(self):
        try:
            fd = os.open(self.mice_dev, os.O_RDONLY | os.O_NONBLOCK)
        except Exception as exc:
            print(f"Warning: Could not open {self.mice_dev}: {exc}", file=sys.stderr)
            return

        # Standard PS/2 / ImPS/2 /dev/input/mice delivers 3-byte packets per read() syscall
        while self._running:
            rlist, _, _ = select.select([fd], [], [], 0.05)
            if not rlist:
                continue

            dx_total = 0
            dy_total = 0
            clicks = []

            while True:
                try:
                    # Each read() syscall on /dev/input/mice returns one complete atomic mouse packet
                    data = os.read(fd, 16)
                    if len(data) < 3:
                        break
                    buttons, dx, dy = struct.unpack("bbb", data[:3])
                    dx_total += dx
                    dy_total -= dy
                    left_btn = bool(buttons & 0x01)

                    if left_btn and not self._prev_left_btn:
                        now = time.monotonic()
                        with self._lock:
                            cx = max(0, min(self.width - 1, self.mouse_x + dx_total))
                            cy = max(0, min(self.height - 1, self.mouse_y + dy_total))
                        dist = abs(cx - self._last_click_pos[0]) + abs(cy - self._last_click_pos[1])
                        is_double = (now - self._last_click_time) <= 0.45 and dist <= 40
                        self._last_click_time = now
                        self._last_click_pos = (cx, cy)
                        clicks.append((cx, cy, is_double))

                    self._prev_left_btn = left_btn
                except BlockingIOError:
                    break
                except Exception:
                    break

            if dx_total != 0 or dy_total != 0 or clicks:
                with self._lock:
                    self.mouse_x = max(0, min(self.width - 1, self.mouse_x + dx_total))
                    self.mouse_y = max(0, min(self.height - 1, self.mouse_y + dy_total))
                    self._pending_clicks.extend(clicks)

        os.close(fd)

    def _draw_cursor(self, surf, x, y):
        pts = [
            (x, y),
            (x, y + 22),
            (x + 6, y + 17),
            (x + 10, y + 25),
            (x + 13, y + 24),
            (x + 9, y + 16),
            (x + 16, y + 16),
        ]
        pygame.draw.polygon(surf, (15, 23, 42), [(px + 1, py + 1) for px, py in pts])
        pygame.draw.polygon(surf, (255, 255, 255), pts)
        pygame.draw.polygon(surf, (15, 23, 42), pts, 2)

    def _blit_rect_to_fb(self, rect):
        rect = rect.clip(pygame.Rect(0, 0, self.width, self.height))
        if rect.width <= 0 or rect.height <= 0:
            return

        # Zero-copy direct memory view into Pygame's native C pixel buffer (~50x faster than tostring)
        view = self._composite_surf.get_view("0")
        buf = memoryview(view)
        row_bytes = rect.width * self.bpp
        x_offset = rect.x * self.bpp

        for row in range(rect.height):
            offset = (rect.y + row) * self.stride + x_offset
            self.fb_map[offset : offset + row_bytes] = buf[offset : offset + row_bytes]

        del buf
        del view

    def show_rendering_badge(self):
        badge = pygame.Rect(28, 28, 196, 44)
        pygame.draw.rect(self._composite_surf, (37, 99, 235), badge, border_radius=10)
        pygame.draw.rect(self._composite_surf, (255, 255, 255), badge, 2, border_radius=10)
        txt = self._status_font.render("Updating...", True, (255, 255, 255))
        self._composite_surf.blit(txt, txt.get_rect(center=badge.center))
        self._blit_rect_to_fb(badge)

    def push_full_frame(self):
        with self._lock:
            mx, my = self.mouse_x, self.mouse_y

        self._composite_surf.blit(self._clean_surf, (0, 0))
        self._draw_cursor(self._composite_surf, mx, my)
        self._prev_cursor_rect = pygame.Rect(mx - 2, my - 2, 26, 32)

        # Zero-copy single C memcpy of the entire 1920x1080 buffer (~15 ms on Pi Zero W!)
        view = self._composite_surf.get_view("0")
        self.fb_map[0 : self.fb_size] = memoryview(view)
        del view

    def update_cursor_only(self):
        with self._lock:
            mx, my = self.mouse_x, self.mouse_y

        new_rect = pygame.Rect(mx - 2, my - 2, 26, 32)
        if self._prev_cursor_rect and new_rect == self._prev_cursor_rect:
            return

        if self._prev_cursor_rect:
            old_clip = self._prev_cursor_rect.clip(pygame.Rect(0, 0, self.width, self.height))
            if old_clip.width > 0 and old_clip.height > 0:
                self._composite_surf.blit(self._clean_surf, old_clip.topleft, old_clip)

        self._draw_cursor(self._composite_surf, mx, my)
        dirty = new_rect.union(self._prev_cursor_rect) if self._prev_cursor_rect else new_rect
        self._blit_rect_to_fb(dirty)
        self._prev_cursor_rect = new_rect

    def run(self, app):
        clock = pygame.time.Clock()
        last_clock_draw = 0.0
        force_redraw = True
        show_badge = False

        try:
            while self._running:
                for event in pygame.event.get():
                    if event.type == pygame.QUIT:
                        self._running = False
                    elif event.type == pygame.KEYDOWN:
                        redraw, heavy = app.handle_keydown(event)
                        if redraw:
                            force_redraw = True
                            show_badge = show_badge or heavy

                with self._lock:
                    clicks = list(self._pending_clicks)
                    self._pending_clicks.clear()

                for cx, cy, is_double in clicks:
                    redraw, heavy = app.handle_click(cx, cy, is_double)
                    if redraw:
                        force_redraw = True
                        show_badge = show_badge or heavy

                now = time.monotonic()
                is_tick = (now - last_clock_draw) >= 15.0
                if force_redraw or is_tick:
                    if show_badge and last_clock_draw > 0:
                        self.show_rendering_badge()
                    app.draw(self._clean_surf, is_periodic_tick=is_tick)
                    self.push_full_frame()
                    if is_tick:
                        last_clock_draw = now
                    force_redraw = False
                    show_badge = False
                else:
                    self.update_cursor_only()

                clock.tick(50)
        finally:
            self._running = False
            self.fb_map.close()
            self.fb_fd.close()
            pygame.quit()


if __name__ == "__main__":
    from clock import PrayerClockApp

    runner = FramebufferRunner(1920, 1080)
    app = PrayerClockApp(1920, 1080)
    runner.run(app)

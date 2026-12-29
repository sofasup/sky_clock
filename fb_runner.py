import os
import sys
import time
import mmap
import fcntl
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

        # _clean_surf holds the clock/UI frame WITHOUT the mouse cursor
        self._clean_surf = pygame.Surface((self.width, self.height), depth=32)
        # _composite_surf holds _clean_surf + the drawn cursor for dirty-rect blitting
        self._composite_surf = pygame.Surface((self.width, self.height), depth=32)

        self.fb_fd = open(self.fb_dev, "r+b", buffering=0)
        self.fb_map = mmap.mmap(self.fb_fd.fileno(), self.fb_size, mmap.MAP_SHARED, mmap.PROT_WRITE | mmap.PROT_READ)

        # Mouse state
        self._lock = threading.Lock()
        self.mouse_x = self.width // 2
        self.mouse_y = self.height // 2
        self._prev_cursor_rect = None
        self._pending_clicks = []  # list of (x, y, is_double)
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

        while self._running:
            rlist, _, _ = select.select([fd], [], [], 0.05)
            if not rlist:
                continue

            dx_total = 0
            dy_total = 0
            clicks = []

            # Coalesce all queued mouse packets in one pass so cursor motion never lags
            while True:
                try:
                    data = os.read(fd, 3)
                    if len(data) < 3:
                        break
                    buttons, dx, dy = struct.unpack("bbb", data)
                    dx_total += dx
                    dy_total -= dy  # /dev/input/mice Y axis is inverted
                    left_btn = bool(buttons & 0x01)

                    if left_btn and not self._prev_left_btn:
                        now = time.monotonic()
                        with self._lock:
                            cx = max(0, min(self.width - 1, self.mouse_x + dx_total))
                            cy = max(0, min(self.height - 1, self.mouse_y + dy_total))
                        dist = abs(cx - self._last_click_pos[0]) + abs(cy - self._last_click_pos[1])
                        is_double = (now - self._last_click_time) <= 0.42 and dist <= 35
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
        # Crisp white pointer arrow with dark outline (fits inside 24x28 box)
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

        sub = self._composite_surf.subsurface(rect)
        raw = pygame.image.tostring(sub, "BGRA")
        row_bytes = rect.width * self.bpp
        x_offset = rect.x * self.bpp

        for row in range(rect.height):
            fb_offset = (rect.y + row) * self.stride + x_offset
            src_offset = row * row_bytes
            self.fb_map[fb_offset : fb_offset + row_bytes] = raw[src_offset : src_offset + row_bytes]

    def push_full_frame(self):
        with self._lock:
            mx, my = self.mouse_x, self.mouse_y

        self._composite_surf.blit(self._clean_surf, (0, 0))
        self._draw_cursor(self._composite_surf, mx, my)
        self._prev_cursor_rect = pygame.Rect(mx - 2, my - 2, 26, 32)

        full_raw = pygame.image.tostring(self._composite_surf, "BGRA")
        self.fb_map[0 : self.fb_size] = full_raw

    def update_cursor_only(self):
        with self._lock:
            mx, my = self.mouse_x, self.mouse_y

        new_rect = pygame.Rect(mx - 2, my - 2, 26, 32)
        if self._prev_cursor_rect and new_rect == self._prev_cursor_rect:
            return

        # Restore clean background over previous cursor box
        if self._prev_cursor_rect:
            old_clip = self._prev_cursor_rect.clip(pygame.Rect(0, 0, self.width, self.height))
            if old_clip.width > 0 and old_clip.height > 0:
                self._composite_surf.blit(self._clean_surf, old_clip.topleft, old_clip)

        # Draw cursor at new coordinates
        self._draw_cursor(self._composite_surf, mx, my)

        # Write ONLY the union dirty rectangle (~4 KB instead of 8.29 MB) to /dev/fb0
        dirty = new_rect.union(self._prev_cursor_rect) if self._prev_cursor_rect else new_rect
        self._blit_rect_to_fb(dirty)
        self._prev_cursor_rect = new_rect

    def run(self, app):
        clock = pygame.time.Clock()
        last_clock_draw = 0.0
        force_redraw = True

        try:
            while self._running:
                # 1. Drain keyboard events (if USB keyboard attached)
                for event in pygame.event.get():
                    if event.type == pygame.QUIT:
                        self._running = False
                    elif event.type == pygame.KEYDOWN:
                        if app.handle_keydown(event):
                            force_redraw = True

                # 2. Drain mouse clicks & double-clicks
                with self._lock:
                    clicks = list(self._pending_clicks)
                    self._pending_clicks.clear()

                for cx, cy, is_double in clicks:
                    if app.handle_click(cx, cy, is_double):
                        force_redraw = True

                # 3. Redraw full clock surface only every 15s or on setting change
                now = time.monotonic()
                if force_redraw or (now - last_clock_draw) >= 15.0:
                    app.draw(self._clean_surf)
                    self.push_full_frame()
                    last_clock_draw = now
                    force_redraw = False
                else:
                    # 50 FPS lightweight cursor-only update
                    self.update_cursor_only()

                clock.tick(50)
        finally:
            self._running = False
            self.fb_map.close()
            self.fb_fd.close()
            pygame.quit()

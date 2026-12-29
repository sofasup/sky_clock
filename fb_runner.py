#!/usr/bin/env python3
"""
Direct /dev/fb0 Framebuffer + /dev/input/mice Runner for clock.py
Zero Xorg, zero Wayland, zero browser — runs directly on Linux framebuffer.
"""
import os
import struct
import threading
import time

os.environ["SDL_VIDEODRIVER"] = "dummy"
os.environ["SDL_AUDIODRIVER"] = "dummy"

import pygame
import clock as clock_app

def read_fb_info():
    with open("/sys/class/graphics/fb0/virtual_size", "r") as f:
        w, h = map(int, f.read().strip().split(","))
    with open("/sys/class/graphics/fb0/bits_per_pixel", "r") as f:
        bpp = int(f.read().strip())
    return w, h, bpp

class DirectFramebufferApp(clock_app.PrayerClockApp):
    def __init__(self):
        self.fb_w, self.fb_h, self.fb_bpp = read_fb_info()
        pygame.init()

        self.screen_w = self.fb_w
        self.screen_h = self.fb_h
        # Create 32-bit BGRA surface matching Linux /dev/fb0 byte order
        self.screen = pygame.Surface((self.screen_w, self.screen_h), depth=32)

        self.cfg = clock_app.load_settings()
        self.settings_open = False
        self.last_mouse_activity = time.monotonic()
        self.last_click_time = 0.0
        self.last_click_pos = (0, 0)
        self.status_msg = ""
        self.buttons = []

        self.speed_idx = 0
        self.sim_time_sec = time.time() + float(self.cfg.get("time_offset_sec", 0.0))
        self.last_frame_mono = time.monotonic()

        self.dial_size = min(self.screen_w, self.screen_h)
        self.dial_surface = pygame.Surface((self.dial_size, self.dial_size))

        reg = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
        bld = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
        self.font_title = pygame.font.Font(bld, 24)
        self.font_sub = pygame.font.Font(reg, 17)
        self.font_prayer = pygame.font.Font(bld, 15)
        self.font_tick_time = pygame.font.Font(bld, 12)
        self.font_ui = pygame.font.Font(bld, 17)
        self.font_ui_sm = pygame.font.Font(reg, 14)

        arabic_path = "/usr/share/fonts/truetype/arabeyes/ae_AlArabiya.ttf"
        if os.path.exists(arabic_path):
            self.font_arabic = pygame.font.Font(arabic_path, 16)
        else:
            self.font_arabic = pygame.font.Font(bld, 15)

        self.cached_day_key = ""
        self.cached_astro = None

        # Mouse tracking state (/dev/input/mice)
        self.mouse_x = self.screen_w // 2
        self.mouse_y = self.screen_h // 2
        self.mouse_visible = False
        self.pending_clicks = []
        self._lock = threading.Lock()

        self.fb_file = open("/dev/fb0", "wb")
        t = threading.Thread(target=self._mouse_reader_loop, daemon=True)
        t.start()

    def _mouse_reader_loop(self):
        """Reads standard 3-byte PS/2 packets from /dev/input/mice (USB & Bluetooth mice)."""
        while True:
            try:
                with open("/dev/input/mice", "rb") as mdev:
                    prev_left = False
                    while True:
                        pkt = mdev.read(3)
                        if len(pkt) < 3:
                            break
                        b0, dx, dy = struct.unpack("Bbb", pkt)
                        left = bool(b0 & 0x01)
                        with self._lock:
                            self.mouse_x = max(0, min(self.screen_w - 1, self.mouse_x + dx))
                            self.mouse_y = max(0, min(self.screen_h - 1, self.mouse_y - dy))
                            self.last_mouse_activity = time.monotonic()
                            self.mouse_visible = True
                            if left and not prev_left:
                                self.pending_clicks.append((self.mouse_x, self.mouse_y, time.monotonic()))
                        prev_left = left
            except Exception:
                time.sleep(1.0)

    def draw_cursor(self):
        if not self.mouse_visible:
            return
        x, y = int(self.mouse_x), int(self.mouse_y)
        pts = [(x, y), (x, y + 22), (x + 6, y + 17), (x + 11, y + 26), (x + 14, y + 24), (x + 9, y + 15), (x + 16, y + 15)]
        pygame.draw.polygon(self.screen, (255, 255, 255), pts)
        pygame.draw.polygon(self.screen, (15, 23, 42), pts, 2)

    def push_to_fb0(self):
        raw = pygame.image.tostring(self.screen, "BGRA")
        self.fb_file.seek(0)
        self.fb_file.write(raw)
        self.fb_file.flush()

    def run(self):
        clock = pygame.time.Clock()
        # Hide blinking text cursor on tty1
        try:
            with open("/sys/class/graphics/fbcon/cursor_blink", "w") as f:
                f.write("0")
        except Exception:
            pass

        while True:
            now_mono = time.monotonic()
            dt_real = now_mono - self.last_frame_mono
            self.last_frame_mono = now_mono

            speed_mult = getattr(clock_app, "SPEED_MODES", [("1x (Live)", 1.0)])[self.speed_idx][1]
            if speed_mult == 1.0:
                self.sim_time_sec = time.time() + float(self.cfg.get("time_offset_sec", 0.0))
            elif speed_mult > 0.0:
                self.sim_time_sec += dt_real * speed_mult

            with self._lock:
                clicks = list(self.pending_clicks)
                self.pending_clicks.clear()
                last_act = self.last_mouse_activity

            for pos_x, pos_y, click_t in clicks:
                pos = (pos_x, pos_y)
                if self.settings_open:
                    for rect, cb in self.buttons:
                        if rect.collidepoint(pos):
                            cb()
                            self._last_dial_draw = 0.0
                            break
                else:
                    dt_click = click_t - self.last_click_time
                    dist_sq = (pos[0] - self.last_click_pos[0]) ** 2 + (pos[1] - self.last_click_pos[1]) ** 2
                    if dt_click <= 0.55 and dist_sq <= 1600:
                        self.settings_open = True
                        self.last_click_time = 0.0
                    else:
                        self.last_click_time = click_t
                        self.last_click_pos = pos

            if self.settings_open and (now_mono - last_act) >= 60.0:
                self.close_settings()

            if not self.settings_open and (now_mono - last_act) >= 4.0:
                self.mouse_visible = False

            self.draw_frame()
            self.draw_cursor()
            self.push_to_fb0()

            target_fps = 12 if (self.settings_open or self.speed_idx != 0 or self.mouse_visible) else 1
            clock.tick(target_fps)

if __name__ == "__main__":
    DirectFramebufferApp().run()

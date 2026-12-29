#!/usr/bin/env python3
"""
Astronomical Prayer Clock — Low-RAM Pygame Kiosk Edition for Raspberry Pi Zero W
Renders directly to HDMI framebuffer (KMSDRM) without X11/Wayland/Browser.
"""

import datetime
import json
import math
import os
import time
import urllib.request

# Ensure SDL renders directly to HDMI framebuffer on Raspberry Pi OS Lite
if "DISPLAY" not in os.environ and "WAYLAND_DISPLAY" not in os.environ:
    os.environ.setdefault("SDL_VIDEODRIVER", "kmsdrm")

import pygame
import pygame.gfxdraw

CONFIG_PATH = os.path.expanduser("~/sky_clock/clock_settings.json")

CITIES = [
    {"name": "Richardson, TX", "lat": 32.9483, "lon": -96.7299, "utc": -6.0, "dst": "US"},
    {"name": "Dallas, TX", "lat": 32.7767, "lon": -96.7970, "utc": -6.0, "dst": "US"},
    {"name": "Houston, TX", "lat": 29.7604, "lon": -95.3698, "utc": -6.0, "dst": "US"},
    {"name": "Austin, TX", "lat": 30.2672, "lon": -97.7431, "utc": -6.0, "dst": "US"},
    {"name": "New York, NY", "lat": 40.7128, "lon": -74.0060, "utc": -5.0, "dst": "US"},
    {"name": "Chicago, IL", "lat": 41.8781, "lon": -87.6298, "utc": -6.0, "dst": "US"},
    {"name": "Los Angeles, CA", "lat": 34.0522, "lon": -118.2437, "utc": -8.0, "dst": "US"},
    {"name": "San Francisco, CA", "lat": 37.7749, "lon": -122.4194, "utc": -8.0, "dst": "US"},
    {"name": "Seattle, WA", "lat": 47.6062, "lon": -122.3321, "utc": -8.0, "dst": "US"},
    {"name": "Denver, CO", "lat": 39.7392, "lon": -104.9903, "utc": -7.0, "dst": "US"},
    {"name": "Phoenix, AZ", "lat": 33.4484, "lon": -112.0740, "utc": -7.0, "dst": "NONE"},
    {"name": "Atlanta, GA", "lat": 33.7490, "lon": -84.3880, "utc": -5.0, "dst": "US"},
    {"name": "Miami, FL", "lat": 25.7617, "lon": -80.1918, "utc": -5.0, "dst": "US"},
    {"name": "Washington, DC", "lat": 38.9072, "lon": -77.0369, "utc": -5.0, "dst": "US"},
    {"name": "Dearborn, MI", "lat": 42.3223, "lon": -83.1763, "utc": -5.0, "dst": "US"},
    {"name": "Toronto, Canada", "lat": 43.6532, "lon": -79.3832, "utc": -5.0, "dst": "US"},
    {"name": "London, UK", "lat": 51.5072, "lon": -0.1276, "utc": 0.0, "dst": "EU"},
    {"name": "Paris, France", "lat": 48.8566, "lon": 2.3522, "utc": 1.0, "dst": "EU"},
    {"name": "Berlin, Germany", "lat": 52.5200, "lon": 13.4050, "utc": 1.0, "dst": "EU"},
    {"name": "Istanbul, Turkey", "lat": 41.0082, "lon": 28.9784, "utc": 3.0, "dst": "NONE"},
    {"name": "Mecca, Saudi Arabia", "lat": 21.4225, "lon": 39.8262, "utc": 3.0, "dst": "NONE"},
    {"name": "Medina, Saudi Arabia", "lat": 24.4672, "lon": 39.6024, "utc": 3.0, "dst": "NONE"},
    {"name": "Riyadh, Saudi Arabia", "lat": 24.7136, "lon": 46.6753, "utc": 3.0, "dst": "NONE"},
    {"name": "Dubai, UAE", "lat": 25.2048, "lon": 55.2708, "utc": 4.0, "dst": "NONE"},
    {"name": "Doha, Qatar", "lat": 25.2854, "lon": 51.5310, "utc": 3.0, "dst": "NONE"},
    {"name": "Kuwait City, Kuwait", "lat": 29.3759, "lon": 47.9774, "utc": 3.0, "dst": "NONE"},
    {"name": "Amman, Jordan", "lat": 31.9454, "lon": 35.9284, "utc": 3.0, "dst": "NONE"},
    {"name": "Jerusalem", "lat": 31.7683, "lon": 35.2137, "utc": 2.0, "dst": "EU"},
    {"name": "Baghdad, Iraq", "lat": 33.3152, "lon": 44.3661, "utc": 3.0, "dst": "NONE"},
    {"name": "Tehran, Iran", "lat": 35.6892, "lon": 51.3890, "utc": 3.5, "dst": "NONE"},
    {"name": "Cairo, Egypt", "lat": 30.0444, "lon": 31.2357, "utc": 2.0, "dst": "NONE"},
    {"name": "Casablanca, Morocco", "lat": 33.5731, "lon": -7.5898, "utc": 1.0, "dst": "NONE"},
    {"name": "Karachi, Pakistan", "lat": 24.8607, "lon": 67.0011, "utc": 5.0, "dst": "NONE"},
    {"name": "Lahore, Pakistan", "lat": 31.5204, "lon": 74.3587, "utc": 5.0, "dst": "NONE"},
    {"name": "New Delhi, India", "lat": 28.6139, "lon": 77.2090, "utc": 5.5, "dst": "NONE"},
    {"name": "Dhaka, Bangladesh", "lat": 23.8103, "lon": 90.4125, "utc": 6.0, "dst": "NONE"},
    {"name": "Kuala Lumpur, Malaysia", "lat": 3.1390, "lon": 101.6869, "utc": 8.0, "dst": "NONE"},
    {"name": "Singapore", "lat": 1.3521, "lon": 103.8198, "utc": 8.0, "dst": "NONE"},
    {"name": "Jakarta, Indonesia", "lat": -6.2088, "lon": 106.8456, "utc": 7.0, "dst": "NONE"},
    {"name": "Tokyo, Japan", "lat": 35.6762, "lon": 139.6503, "utc": 9.0, "dst": "NONE"},
    {"name": "Sydney, Australia", "lat": -33.8688, "lon": 151.2093, "utc": 10.0, "dst": "AU"},
]

TICK_MODES = [
    ("seasonal_plain", "1/12 Day & Night"),
    ("seasonal_arabic", "1/12 Day & Night (Arabic)"),
    ("seasonal_time", "1/12 Day & Night (AM/PM)"),
    ("standard", "Standard 24h"),
]

SPEED_PRESETS = [
    ("1x (Live)", 1.0),
    ("Pause", 0.0),
    ("1 min / sec", 60.0),
    ("1 hr / sec", 3600.0),
    ("6 hrs / sec", 21600.0),
    ("1 day / sec", 86400.0),
    ("7 days / sec", 604800.0),
]

# Classical Arabic Seasonal Hours (Al-Tha'alibi, Fiqh al-Lughah)
DAY_HOURS_ARABIC = [
    ("الشُّرُوق", "Al-Shuruq"), ("البُكُور", "Al-Bukur"),
    ("الغُدْوَة", "Al-Ghudwah"), ("الضُّحَى", "Al-Duha"),
    ("الهَاجِرَة", "Al-Hajirah"), ("الظَّهِيرَة", "Al-Dhahirah"),
    ("الرَّوَاح", "Al-Rawah"), ("العَصْر", "Al-'Asr"),
    ("القَصْر", "Al-Qasr"), ("الأَصِيل", "Al-Asil"),
    ("العَشِيّ", "Al-'Ashiyy"), ("الغُرُوب", "Al-Ghurub"),
]

NIGHT_HOURS_ARABIC = [
    ("الشَّفَق", "Al-Shafaq"), ("الغَسَق", "Al-Ghassaq"),
    ("العَتَمَة", "Al-'Atamah"), ("السُّدْفَة", "Al-Sudfah"),
    ("الفَحْمَة", "Al-Fahmah"), ("الزُّلَّة", "Al-Zullah"),
    ("الزُّلْفَة", "Al-Zulfah"), ("البُهْرَة", "Al-Buhrah"),
    ("السَّحَر", "Al-Sahar"), ("الفَجْر", "Al-Fajr"),
    ("الصُّبْح", "Al-Subh"), ("الصَّبَاح", "Al-Sabah"),
]

# Colors
BG_COLOR = (11, 15, 25)
NIGHT_COLOR = (17, 24, 39)
RIM_COLOR = (229, 231, 235)
FAJR_COLOR = (135, 206, 250)
SUNRISE_COLOR = (255, 250, 205)
DHUHR_COLOR = (255, 215, 0)
ASR_COLOR = (255, 179, 71)
MAGHRIB_COLOR = (30, 58, 138)
WHITE = (248, 250, 252)
MUTED = (203, 213, 225)
GOLD = (251, 191, 36)
DARK_INK = (15, 23, 42)


# =============================================================================
# 1. Pure-Python Closed-Form Astronomical Engine (O(1), Zero Internet)
# =============================================================================
PI = math.pi
RAD = PI / 180.0
DAY_SEC = 86400.0
J1970 = 2440588.0
J2000 = 2451545.0
OBLIQUITY = RAD * 23.4397
J0 = 0.0009


def to_julian(unix_sec):
    return unix_sec / DAY_SEC - 0.5 + J1970


def from_julian(j):
    return (j + 0.5 - J1970) * DAY_SEC


def to_days(unix_sec):
    return to_julian(unix_sec) - J2000


def right_ascension(l, b):
    return math.atan2(
        math.sin(l) * math.cos(OBLIQUITY) - math.tan(b) * math.sin(OBLIQUITY),
        math.cos(l),
    )


def declination(l, b):
    return math.asin(
        math.sin(b) * math.cos(OBLIQUITY)
        + math.cos(b) * math.sin(OBLIQUITY) * math.sin(l)
    )


def altitude(H, phi, dec):
    return math.asin(
        math.sin(phi) * math.sin(dec) + math.cos(phi) * math.cos(dec) * math.cos(H)
    )


def sidereal_time(d, lw):
    return RAD * (280.16 + 360.9856235 * d) - lw


def solar_mean_anomaly(d):
    return RAD * (357.5291 + 0.98560028 * d)


def ecliptic_longitude(M):
    C = RAD * (
        1.9148 * math.sin(M)
        + 0.02 * math.sin(2.0 * M)
        + 0.0003 * math.sin(3.0 * M)
    )
    return M + C + RAD * 102.9372 + PI


def sun_coords(d):
    M = solar_mean_anomaly(d)
    L = ecliptic_longitude(M)
    return declination(L, 0.0), right_ascension(L, 0.0)


def hour_angle(h, phi, dec):
    val = (math.sin(h) - math.sin(phi) * math.sin(dec)) / (
        math.cos(phi) * math.cos(dec)
    )
    return math.acos(max(-1.0, min(1.0, val)))


def get_set_j(h, lw, phi, dec, n, M, L):
    w = hour_angle(h, phi, dec)
    a = J0 + (w + lw) / (2.0 * PI) + n
    return J2000 + a + 0.0053 * math.sin(M) - 0.0069 * math.sin(2.0 * L)


def compute_sun_times(midday_unix, lat, lon):
    lw = RAD * -lon
    phi = RAD * lat
    d = to_days(midday_unix)
    n = round(d - J0 - lw / (2.0 * PI))
    ds = J0 + lw / (2.0 * PI) + n
    M = solar_mean_anomaly(ds)
    L = ecliptic_longitude(M)
    dec = declination(L, 0.0)
    Jnoon = J2000 + ds + 0.0053 * math.sin(M) - 0.0069 * math.sin(2.0 * L)

    def pair(angle_rad):
        Jset = get_set_j(angle_rad, lw, phi, dec, n, M, L)
        Jrise = Jnoon - (Jset - Jnoon)
        return from_julian(Jrise), from_julian(Jset)

    sunrise, sunset = pair(-0.833 * RAD)
    fajr, isha = pair(-15.0 * RAD)

    noon_alt = max(0.01, PI / 2.0 - abs(phi - dec))
    asr_alt = math.atan(1.0 / (1.0 + 1.0 / math.tan(noon_alt)))
    asr = from_julian(get_set_j(asr_alt, lw, phi, dec, n, M, L))

    return {
        "fajr": fajr,
        "sunrise": sunrise,
        "dhuhr": from_julian(Jnoon),
        "asr": asr,
        "maghrib": sunset,
        "isha": isha,
    }


def moon_coords(d):
    L = RAD * (218.316 + 13.176396 * d)
    M = RAD * (134.963 + 13.064993 * d)
    F = RAD * (93.272 + 13.229350 * d)
    l = L + RAD * 6.289 * math.sin(M)
    b = RAD * 5.128 * math.sin(F)
    dist = 385001.0 - 20905.0 * math.cos(M)
    return right_ascension(l, b), declination(l, b), dist


def moon_alt(unix_sec, lat, lon):
    lw = RAD * -lon
    phi = RAD * lat
    d = to_days(unix_sec)
    ra, dec, _ = moon_coords(d)
    H = sidereal_time(d, lw) - ra
    h = altitude(H, phi, dec)
    return h + RAD * 0.017 / math.tan(h + RAD * 10.26 / (h + RAD * 5.10))


def compute_moon_illumination(unix_sec):
    d = to_days(unix_sec)
    s_dec, s_ra = sun_coords(d)
    m_ra, m_dec, m_dist = moon_coords(d)
    s_dist = 149598000.0
    phi = math.acos(
        max(
            -1.0,
            min(
                1.0,
                math.sin(s_dec) * math.sin(m_dec)
                + math.cos(s_dec) * math.cos(m_dec) * math.cos(s_ra - m_ra),
            ),
        )
    )
    inc = math.atan2(s_dist * math.sin(phi), m_dist - s_dist * math.cos(phi))
    angle = math.atan2(
        math.cos(s_dec) * math.sin(s_ra - m_ra),
        math.sin(s_dec) * math.cos(m_dec)
        - math.cos(s_dec) * math.sin(m_dec) * math.cos(s_ra - m_ra),
    )
    fraction = (1.0 + math.cos(inc)) / 2.0
    phase = 0.5 + 0.5 * inc * (-1.0 if angle < 0 else 1.0) / PI
    return fraction, phase


def compute_moon_times(midnight_utc_unix, lat, lon):
    hc = 0.133 * RAD
    h0 = moon_alt(midnight_utc_unix, lat, lon) - hc
    rise_h = None
    set_h = None

    for i in range(1, 25, 2):
        h1 = moon_alt(midnight_utc_unix + i * 3600.0, lat, lon) - hc
        h2 = moon_alt(midnight_utc_unix + (i + 1) * 3600.0, lat, lon) - hc
        a = (h0 + h2) / 2.0 - h1
        b = (h2 - h0) / 2.0
        if abs(a) < 1e-12:
            h0 = h2
            continue
        xe = -b / (2.0 * a)
        ye = (a * xe + b) * xe + h1
        disc = b * b - 4.0 * a * h1
        roots = 0
        x1 = 0.0
        x2 = 0.0
        if disc >= 0.0:
            dx = math.sqrt(disc) / (abs(a) * 2.0)
            x1 = xe - dx
            x2 = xe + dx
            if abs(x1) <= 1.0:
                roots += 1
            if abs(x2) <= 1.0:
                roots += 1
            if x1 < -1.0:
                x1 = x2

        if roots == 1:
            if h0 < 0.0:
                rise_h = i + x1
            else:
                set_h = i + x1
        elif roots == 2:
            rise_h = i + (x2 if ye < 0.0 else x1)
            set_h = i + (x1 if ye < 0.0 else x2)

        if rise_h is not None and set_h is not None:
            break
        h0 = h2

    return (
        midnight_utc_unix + rise_h * 3600.0 if rise_h is not None else None,
        midnight_utc_unix + set_h * 3600.0 if set_h is not None else None,
    )


# =============================================================================
# 2. Timezone & Settings Persistence
# =============================================================================
def get_effective_offset_hours(unix_sec, loc):
    off = float(loc.get("utc", -6.0))
    dst = loc.get("dst", "NONE")
    dt = datetime.datetime.fromtimestamp(unix_sec, tz=datetime.timezone.utc)
    y, m, d = dt.year, dt.month, dt.day
    if dst == "US":
        march1_wd = datetime.date(y, 3, 1).weekday()
        dst_start = 14 - ((march1_wd + 1) % 7)
        nov1_wd = datetime.date(y, 11, 1).weekday()
        dst_end = 7 - ((nov1_wd + 1) % 7)
        if (3 < m < 11) or (m == 3 and d >= dst_start) or (m == 11 and d < dst_end):
            off += 1.0
    elif dst == "EU":
        march31_wd = (datetime.date(y, 3, 31).weekday() + 1) % 7
        dst_start = 31 - march31_wd
        oct31_wd = (datetime.date(y, 10, 31).weekday() + 1) % 7
        dst_end = 31 - oct31_wd
        if (3 < m < 10) or (m == 3 and d >= dst_start) or (m == 10 and d < dst_end):
            off += 1.0
    elif dst == "AU":
        if m < 4 or m > 10:
            off += 1.0
    return off


def shifted_dt(unix_sec, offset_hours):
    return datetime.datetime.fromtimestamp(
        unix_sec + offset_hours * 3600.0, tz=datetime.timezone.utc
    )


def format_time_ampm(unix_sec, offset_hours):
    if unix_sec is None:
        return "--:--"
    dt = shifted_dt(unix_sec, offset_hours)
    h = dt.hour
    m = dt.minute
    ampm = "PM" if h >= 12 else "AM"
    h12 = h % 12 or 12
    return f"{h12}:{m:02d} {ampm}"


def format_date_str(unix_sec, offset_hours):
    dt = shifted_dt(unix_sec, offset_hours)
    return dt.strftime("%B %d, %Y")


def unix_to_angle(unix_sec, offset_hours):
    """12:00 PM at top (-pi/2), 12:00 AM at bottom (+pi/2), clockwise."""
    dt = shifted_dt(unix_sec, offset_hours)
    hrs = dt.hour + dt.minute / 60.0 + dt.second / 3600.0
    return -PI / 2.0 + ((hrs - 12.0) / 24.0) * (2.0 * PI)


def load_settings():
    defaults = {
        "city_idx": 0,
        "custom_city": None,
        "tick_mode_idx": 0,
        "rotation": 0,
        "offset_x": 0,
        "offset_y": 0,
        "time_offset_sec": 0.0,
    }
    try:
        if os.path.exists(CONFIG_PATH):
            with open(CONFIG_PATH, "r", encoding="utf-8") as f:
                data = json.load(f)
                defaults.update(data)
    except Exception:
        pass
    return defaults


def save_settings(cfg):
    try:
        os.makedirs(os.path.dirname(CONFIG_PATH), exist_ok=True)
        with open(CONFIG_PATH, "w", encoding="utf-8") as f:
            json.dump(cfg, f, indent=2)
    except Exception:
        pass


def detect_location_via_wifi():
    """Optional one-time Wi-Fi IP geolocation lookup (never called during clock operation)."""
    req = urllib.request.Request(
        "http://ip-api.com",
        headers={"User-Agent": "PrayerClockPi/1.0"},
    )
    with urllib.request.urlopen(req, timeout=5) as resp:
        data = json.loads(resp.read().decode("utf-8"))
    if data.get("status") != "success":
        raise RuntimeError("Wi-Fi location lookup failed")
    label = f"{data.get('city', 'Detected')}, {data.get('regionName', '')}".strip(", ")
    return {
        "name": label,
        "lat": float(data["lat"]),
        "lon": float(data["lon"]),
        "utc": float(data.get("offset", 0)) / 3600.0,
        "dst": "NONE",
    }


# =============================================================================
# 3. Pygame Rendering Helpers (Low-RAM, Surface-Cached)
# =============================================================================
def draw_filled_wedge(surf, cx, cy, r, start_angle, end_angle, color):
    """Draws an anti-aliased filled circular sector between start_angle and end_angle."""
    span = end_angle - start_angle
    while span < 0:
        span += 2.0 * PI
    while span >= 2.0 * PI:
        span -= 2.0 * PI
    if span < 0.002:
        return

    steps = max(6, int(span * 18))
    pts = [(cx, cy)]
    for i in range(steps + 1):
        a = start_angle + (span * i) / steps
        pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    pygame.draw.polygon(surf, color, pts)


def draw_dashed_arc(surf, cx, cy, r, start_angle, end_angle, color, width=2):
    span = end_angle - start_angle
    while span < 0:
        span += 2.0 * PI
    dash_angle = 0.045
    step = dash_angle * 1.8
    a = 0.0
    while a < span:
        a1 = start_angle + a
        a2 = start_angle + min(span, a + dash_angle)
        p1 = (int(cx + r * math.cos(a1)), int(cy + r * math.sin(a1)))
        p2 = (int(cx + r * math.cos(a2)), int(cy + r * math.sin(a2)))
        pygame.draw.line(surf, color, p1, p2, width)
        a += step


def draw_moon_icon(surf, x, y, radius, fraction, phase):
    ix, iy, ir = int(round(x)), int(round(y)), int(round(radius))
    pygame.gfxdraw.filled_circle(surf, ix, iy, ir, (26, 26, 46))
    pygame.gfxdraw.aacircle(surf, ix, iy, ir, (226, 232, 240))

    is_waxing = phase <= 0.5
    steps = 28
    pts = []
    for i in range(steps + 1):
        t = -PI / 2.0 + (PI * i) / steps
        px = x + (1.0 if is_waxing else -1.0) * radius * math.cos(t)
        py = y + radius * math.sin(t)
        pts.append((px, py))

    k = 1.0 - 2.0 * fraction
    for i in range(steps, -1, -1):
        t = -PI / 2.0 + (PI * i) / steps
        px = x + (1.0 if is_waxing else -1.0) * (radius * k) * math.cos(t)
        py = y + radius * math.sin(t)
        pts.append((px, py))

    if len(pts) >= 3:
        pygame.gfxdraw.filled_polygon(surf, pts, (245, 243, 206))


def shape_arabic_visual(text):
    try:
        import arabic_reshaper
        from bidi.algorithm import get_display
        return get_display(arabic_reshaper.reshape(text))
    except ImportError:
        return text


def draw_radial_label(surf, font, cx, cy, radius, angle, text, is_daylight):
    lx = cx + radius * math.cos(angle)
    ly = cy + radius * math.sin(angle)

    deg = -math.degrees(angle)
    if math.cos(angle) < 0:
        deg += 180.0

    fg = DARK_INK if is_daylight else WHITE
    bg = (255, 255, 255) if is_daylight else BG_COLOR

    txt_bg = font.render(text, True, bg)
    txt_fg = font.render(text, True, fg)

    rot_bg = pygame.transform.rotate(txt_bg, deg)
    rot_fg = pygame.transform.rotate(txt_fg, deg)

    rect = rot_fg.get_rect(center=(int(lx), int(ly)))
    surf.blit(rot_bg, (rect.x + 1, rect.y + 1))
    surf.blit(rot_fg, rect)


# =============================================================================
# 4. Main Application & Interactive Double-Click Settings Overlay
# =============================================================================
class PrayerClockApp:
    def __init__(self):
        pygame.init()
        info = pygame.display.Info()
        self.screen_w = 1280
        self.screen_h = 720
        self.screen = pygame.display.set_mode(
            (1280, 720), pygame.NOFRAME
        )
        pygame.display.set_caption("Astronomical Prayer Clock")

        self.cfg = load_settings()
        self.settings_open = False
        self.last_mouse_activity = time.monotonic()
        self.last_click_time = 0.0
        self.last_click_pos = (0, 0)
        self.status_msg = ""
        self.buttons = []

        # Simulation / Speed-up state (always starts at 1x Live on boot)
        self.speed_idx = 0
        self.sim_time_sec = time.time() + float(self.cfg.get("time_offset_sec", 0.0))
        self.last_loop_mono = time.monotonic()

        self.dial_size = min(self.screen_w, self.screen_h)
        self.dial_surface = pygame.Surface((self.dial_size, self.dial_size))

        reg = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
        bld = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
        self.font_title = pygame.font.Font(bld, 20)
        self.font_sub = pygame.font.Font(reg, 14)
        self.font_prayer = pygame.font.Font(bld, 13)
        self.font_tick_time = pygame.font.Font(bld, 10)
        self.font_ui = pygame.font.Font(bld, 15)
        self.font_ui_sm = pygame.font.Font(reg, 13)

        arabic_path = "/usr/share/fonts/truetype/arabeyes/ae_AlArabiya.ttf"
        if os.path.exists(arabic_path):
            self.font_arabic = pygame.font.Font(arabic_path, 14)
        else:
            self.font_arabic = pygame.font.SysFont("dejavusans", 13, bold=True)

        self.cached_day_key = ""
        self.cached_astro = None

    def active_location(self):
        if self.cfg.get("custom_city") and self.cfg.get("city_idx") == -1:
            return self.cfg["custom_city"]
        idx = max(0, min(len(CITIES) - 1, int(self.cfg.get("city_idx", 0))))
        return CITIES[idx]

    def effective_now(self):
        return self.sim_time_sec

    def get_astro_for_day(self, now_sec, loc, offset_hours):
        dt = shifted_dt(now_sec, offset_hours)
        key = f"{loc['name']}_{dt.year}-{dt.month}-{dt.day}"
        if key != self.cached_day_key or self.cached_astro is None:
            midday_utc = (
                datetime.datetime(
                    dt.year, dt.month, dt.day, 12, 0, 0, tzinfo=datetime.timezone.utc
                ).timestamp()
                - loc["lon"] * 240.0
            )
            midnight_utc = datetime.datetime(
                dt.year, dt.month, dt.day, 0, 0, 0, tzinfo=datetime.timezone.utc
            ).timestamp()
            self.cached_astro = {
                "times": compute_sun_times(midday_utc, loc["lat"], loc["lon"]),
                "prev_times": compute_sun_times(
                    midday_utc - DAY_SEC, loc["lat"], loc["lon"]
                ),
                "next_times": compute_sun_times(
                    midday_utc + DAY_SEC, loc["lat"], loc["lon"]
                ),
                "moon_times": compute_moon_times(
                    midnight_utc, loc["lat"], loc["lon"]
                ),
            }
            self.cached_day_key = key
        return self.cached_astro

    def render_clock_surface(self):
        surf = self.dial_surface
        surf.fill(BG_COLOR)

        S = self.dial_size
        cx = S // 2
        cy = int(S * 0.53)
        R = int(S * 0.355)

        now_sec = self.effective_now()
        loc = self.active_location()
        offset_hours = get_effective_offset_hours(now_sec, loc)
        astro = self.get_astro_for_day(now_sec, loc, offset_hours)

        times = astro["times"]
        prev_times = astro["prev_times"]
        next_times = astro["next_times"]
        moon_rise, moon_set = astro["moon_times"]
        moon_frac, moon_phase = compute_moon_illumination(now_sec)

        tick_mode = TICK_MODES[self.cfg.get("tick_mode_idx", 0) % len(TICK_MODES)][0]
        is_seasonal = tick_mode.startswith("seasonal_")
        has_inner_labels = tick_mode in ("seasonal_arabic", "seasonal_time")

        # 1. Night background circle
        pygame.draw.circle(surf, NIGHT_COLOR, (cx, cy), R)

        # 2. Prayer sky wedges
        def draw_prayer_wedge(t1, t2, color, name):
            a1 = unix_to_angle(t1, offset_hours)
            a2 = unix_to_angle(t2, offset_hours)
            draw_filled_wedge(surf, cx, cy, R, a1, a2, color)

            label_r = R + int(S * 0.068)
            lx = int(cx + label_r * math.cos(a1))
            ly = int(cy + label_r * math.sin(a1))
            lbl1 = self.font_prayer.render(name, True, WHITE)
            lbl2 = self.font_prayer.render(
                format_time_ampm(t1, offset_hours), True, MUTED
            )
            surf.blit(lbl1, lbl1.get_rect(center=(lx, ly - 8)))
            surf.blit(lbl2, lbl2.get_rect(center=(lx, ly + 8)))

        draw_prayer_wedge(times["fajr"], times["sunrise"], FAJR_COLOR, "Fajr")
        draw_prayer_wedge(times["sunrise"], times["dhuhr"], SUNRISE_COLOR, "Sunrise")
        draw_prayer_wedge(times["dhuhr"], times["asr"], DHUHR_COLOR, "Dhuhr")
        draw_prayer_wedge(times["asr"], times["maghrib"], ASR_COLOR, "Asr")
        draw_prayer_wedge(times["maghrib"], times["isha"], MAGHRIB_COLOR, "Maghrib")

        # Label Isha boundary
        isha_a = unix_to_angle(times["isha"], offset_hours)
        label_r = R + int(S * 0.068)
        ix = int(cx + label_r * math.cos(isha_a))
        iy = int(cy + label_r * math.sin(isha_a))
        lbl_i1 = self.font_prayer.render("Isha", True, WHITE)
        lbl_i2 = self.font_prayer.render(
            format_time_ampm(times["isha"], offset_hours), True, MUTED
        )
        surf.blit(lbl_i1, lbl_i1.get_rect(center=(ix, iy - 8)))
        surf.blit(lbl_i2, lbl_i2.get_rect(center=(ix, iy + 8)))

        # 3. Inner Lunar Orbit & Phase Icon
        moon_orbit_r = R * 0.46
        if moon_rise is not None and moon_set is not None:
            ra = unix_to_angle(moon_rise, offset_hours)
            sa = unix_to_angle(moon_set, offset_hours)
            draw_dashed_arc(surf, cx, cy, moon_orbit_r, ra, sa, (203, 213, 225), 2)
            span = sa - ra
            while span < 0:
                span += 2.0 * PI
            ta = ra + span / 2.0
            draw_moon_icon(
                surf,
                cx + moon_orbit_r * math.cos(ta),
                cy + moon_orbit_r * math.sin(ta),
                R * 0.055,
                moon_frac,
                moon_phase,
            )

        # 4. Outer Rim & Tick Marks
        pygame.draw.circle(surf, RIM_COLOR, (cx, cy), R, 2)

        def draw_tick(angle, major, color):
            ir = R * (0.942 if major else 0.964)
            lw = 3 if major else 2
            ca, sa_sin = math.cos(angle), math.sin(angle)
            p1 = (int(cx + ir * ca), int(cy + ir * sa_sin))
            p2 = (int(cx + R * ca), int(cy + R * sa_sin))
            pygame.draw.line(surf, DARK_INK, p1, p2, lw + 2)
            pygame.draw.line(surf, color, p1, p2, lw)

        subtitle_extra = ""
        if is_seasonal:
            day_start = times["sunrise"]
            day_end = times["maghrib"]
            next_sunrise = next_times["sunrise"]
            day_hour = (day_end - day_start) / 12.0
            night_hour = (next_sunrise - day_end) / 12.0

            for i in range(12):
                t_tick = day_start + i * day_hour
                ang = unix_to_angle(t_tick, offset_hours)
                draw_tick(ang, i % 3 == 0, (253, 224, 71))
                if tick_mode == "seasonal_arabic":
                    mid_ang = unix_to_angle(day_start + (i + 0.5) * day_hour, offset_hours)
                    ar_txt = shape_arabic_visual(DAY_HOURS_ARABIC[i][0])
                    draw_radial_label(surf, self.font_arabic, cx, cy, R * 0.855, mid_ang, ar_txt, True)
                elif tick_mode == "seasonal_time":
                    draw_radial_label(
                        surf, self.font_tick_time, cx, cy, R * 0.855, ang,
                        format_time_ampm(t_tick, offset_hours), True
                    )

            for i in range(12):
                t_tick = day_end + i * night_hour
                ang = unix_to_angle(t_tick, offset_hours)
                draw_tick(ang, i % 3 == 0, (147, 197, 253))
                if tick_mode == "seasonal_arabic":
                    mid_ang = unix_to_angle(day_end + (i + 0.5) * night_hour, offset_hours)
                    ar_txt = shape_arabic_visual(NIGHT_HOURS_ARABIC[i][0])
                    draw_radial_label(surf, self.font_arabic, cx, cy, R * 0.855, mid_ang, ar_txt, False)
                elif tick_mode == "seasonal_time":
                    draw_radial_label(
                        surf, self.font_tick_time, cx, cy, R * 0.855, ang,
                        format_time_ampm(t_tick, offset_hours), False
                    )

            active_hr = None
            if day_start <= now_sec < day_end:
                idx = min(11, int((now_sec - day_start) / day_hour))
                active_hr = DAY_HOURS_ARABIC[idx]
            elif day_end <= now_sec < next_sunrise:
                idx = min(11, int((now_sec - day_end) / night_hour))
                active_hr = NIGHT_HOURS_ARABIC[idx]
            elif now_sec < day_start:
                prev_night_hr = (day_start - prev_times["maghrib"]) / 12.0
                idx = max(0, min(11, int((now_sec - prev_times["maghrib"]) / prev_night_hr)))
                active_hr = NIGHT_HOURS_ARABIC[idx]

            cur_str = f" | Hour: {active_hr[1]}" if (tick_mode == "seasonal_arabic" and active_hr) else ""
            subtitle_extra = f" | Day 1/12: {round(day_hour/60)}m · Night 1/12: {round(night_hour/60)}m{cur_str}"
        else:
            for h in range(24):
                ang = -PI / 2.0 + ((h - 12.0) / 24.0) * (2.0 * PI)
                draw_tick(ang, h % 3 == 0, WHITE)

        # 5. Sun Hand (always visible) & Sun Icon (Fajr -> Isha only)
        sun_visible = times["fajr"] <= now_sec <= times["isha"]
        sun_orbit_r = R * (0.72 if has_inner_labels else 0.85)
        hand_len = sun_orbit_r if sun_visible else R * (0.77 if has_inner_labels else 0.94)
        sun_ang = unix_to_angle(now_sec, offset_hours)

        hx = int(cx + hand_len * math.cos(sun_ang))
        hy = int(cy + hand_len * math.sin(sun_ang))
        pygame.draw.line(surf, (217, 119, 6), (cx, cy), (hx, hy), 3)

        if sun_visible:
            sx = int(cx + sun_orbit_r * math.cos(sun_ang))
            sy = int(cy + sun_orbit_r * math.sin(sun_ang))
            pygame.gfxdraw.filled_circle(surf, sx, sy, int(R * 0.088), (253, 224, 71, 90))
            pygame.gfxdraw.filled_circle(surf, sx, sy, int(R * 0.066), (245, 158, 11))
            pygame.gfxdraw.aacircle(surf, sx, sy, int(R * 0.066), (180, 83, 9))

        # 6. Small Earth at Center
        er = int(R * 0.042)
        pygame.gfxdraw.filled_circle(surf, cx, cy, er, (37, 99, 235))
        pygame.gfxdraw.aacircle(surf, cx, cy, er, (191, 219, 254))
        pygame.gfxdraw.filled_ellipse(
            surf, cx - int(er * 0.28), cy - int(er * 0.18), int(er * 0.38), int(er * 0.24), (22, 163, 74)
        )
        pygame.gfxdraw.filled_ellipse(
            surf, cx + int(er * 0.32), cy + int(er * 0.25), int(er * 0.32), int(er * 0.20), (22, 163, 74)
        )

        # 7. Header Title & Date/Moon Readout
        speed_label, speed_mult = SPEED_PRESETS[self.speed_idx]
        speed_tag = f"  [{speed_label}]" if speed_mult != 1.0 else ""
        title_surf = self.font_title.render(
            f"Astronomical Prayer Clock — {loc['name']}{speed_tag}", True, WHITE
        )
        sub_surf = self.font_sub.render(
            f"{format_date_str(now_sec, offset_hours)} | {format_time_ampm(now_sec, offset_hours)} | Moon: {round(moon_frac * 100)}%{subtitle_extra}",
            True,
            MUTED,
        )
        surf.blit(title_surf, title_surf.get_rect(center=(cx, int(S * 0.032))))
        surf.blit(sub_surf, sub_surf.get_rect(center=(cx, int(S * 0.064))))

    def add_btn(self, rect, label, callback, bg=(31, 41, 55), fg=WHITE):
        pygame.draw.rect(self.screen, bg, rect, border_radius=8)
        pygame.draw.rect(self.screen, (75, 85, 99), rect, 1, border_radius=8)
        txt = self.font_ui.render(label, True, fg)
        self.screen.blit(txt, txt.get_rect(center=rect.center))
        self.buttons.append((rect, callback))

    def draw_settings_overlay(self):
        self.buttons = []
        pw, ph = min(650, self.screen_w - 40), min(575, self.screen_h - 30)
        px = (self.screen_w - pw) // 2
        py = (self.screen_h - ph) // 2

        panel = pygame.Rect(px, py, pw, ph)
        pygame.draw.rect(self.screen, (17, 24, 39), panel, border_radius=14)
        pygame.draw.rect(self.screen, (107, 114, 128), panel, 2, border_radius=14)

        loc = self.active_location()
        tick_label = TICK_MODES[self.cfg.get("tick_mode_idx", 0) % len(TICK_MODES)][1]
        speed_label = SPEED_PRESETS[self.speed_idx][0]

        header = self.font_title.render("Clock Settings (Auto-closes in 60s)", True, GOLD)
        self.screen.blit(header, (px + 20, py + 16))

        y = py + 56
        row_h = 52

        # Row 1: Location cycle + Wi-Fi auto-detect
        lbl1 = self.font_ui.render(f"Location: {loc['name']}", True, WHITE)
        self.screen.blit(lbl1, (px + 20, y + 10))
        self.add_btn(pygame.Rect(px + pw - 270, y, 75, 38), "< Prev", lambda: self.cycle_city(-1))
        self.add_btn(pygame.Rect(px + pw - 190, y, 75, 38), "Next >", lambda: self.cycle_city(1))
        self.add_btn(
            pygame.Rect(px + pw - 110, y, 90, 38),
            "Wi-Fi GPS",
            self.trigger_wifi_locate,
            bg=(30, 58, 138),
            fg=(191, 219, 254),
        )
        y += row_h

        # Row 2: Tick Mode
        lbl2 = self.font_ui.render(f"Ticks: {tick_label}", True, WHITE)
        self.screen.blit(lbl2, (px + 20, y + 10))
        self.add_btn(pygame.Rect(px + pw - 180, y, 160, 38), "Change Mode", self.cycle_tick_mode)
        y += row_h

        # Row 3: Time Speed-Up Testing Controls
        lbl_spd = self.font_ui.render(f"Time Speed: {speed_label}", True, WHITE)
        self.screen.blit(lbl_spd, (px + 20, y + 10))
        self.add_btn(pygame.Rect(px + pw - 295, y, 65, 38), "< Slower", lambda: self.cycle_speed(-1))
        self.add_btn(pygame.Rect(px + pw - 224, y, 65, 38), "Faster >", lambda: self.cycle_speed(1))
        self.add_btn(
            pygame.Rect(px + pw - 150, y, 130, 38),
            "Reset to Now",
            self.reset_to_now,
            bg=(180, 83, 9),
        )
        y += row_h

        # Row 4: Screen Orientation (0, 90, 180, 270)
        rot = self.cfg.get("rotation", 0)
        lbl3 = self.font_ui.render(f"Orientation: {rot}°", True, WHITE)
        self.screen.blit(lbl3, (px + 20, y + 10))
        self.add_btn(pygame.Rect(px + pw - 180, y, 160, 38), "Rotate +90°", self.rotate_90)
        y += row_h

        # Row 5: X / Y Position Offset
        ox, oy = self.cfg.get("offset_x", 0), self.cfg.get("offset_y", 0)
        lbl4 = self.font_ui.render(f"Position X: {ox}px  Y: {oy}px", True, WHITE)
        self.screen.blit(lbl4, (px + 20, y + 10))
        self.add_btn(pygame.Rect(px + pw - 265, y, 52, 38), "Left", lambda: self.nudge_pos(-15, 0))
        self.add_btn(pygame.Rect(px + pw - 208, y, 52, 38), "Right", lambda: self.nudge_pos(15, 0))
        self.add_btn(pygame.Rect(px + pw - 151, y, 45, 38), "Up", lambda: self.nudge_pos(0, -15))
        self.add_btn(pygame.Rect(px + pw - 101, y, 52, 38), "Down", lambda: self.nudge_pos(0, 15))
        self.add_btn(pygame.Rect(px + pw - 44, y, 28, 38), "0", self.reset_pos)
        y += row_h

        # Row 6: Offline Date & Time Adjuster
        now_sec = self.effective_now()
        off_h = get_effective_offset_hours(now_sec, loc)
        cur_str = f"{format_date_str(now_sec, off_h)} {format_time_ampm(now_sec, off_h)}"
        lbl5 = self.font_ui_sm.render(f"Clock: {cur_str}", True, GOLD)
        self.screen.blit(lbl5, (px + 20, y + 12))
        self.add_btn(pygame.Rect(px + pw - 255, y, 58, 38), "-1 Day", lambda: self.adjust_time(-86400))
        self.add_btn(pygame.Rect(px + pw - 192, y, 58, 38), "+1 Day", lambda: self.adjust_time(86400))
        self.add_btn(pygame.Rect(px + pw - 129, y, 52, 38), "-1 Hr", lambda: self.adjust_time(-3600))
        self.add_btn(pygame.Rect(px + pw - 72, y, 52, 38), "+1 Hr", lambda: self.adjust_time(3600))
        y += row_h

        # Row 7: Minute fine-tuning + Save & Close
        self.add_btn(pygame.Rect(px + 20, y, 72, 38), "-10 Min", lambda: self.adjust_time(-600))
        self.add_btn(pygame.Rect(px + 98, y, 72, 38), "+10 Min", lambda: self.adjust_time(600))
        self.add_btn(pygame.Rect(px + 176, y, 68, 38), "-1 Min", lambda: self.adjust_time(-60))
        self.add_btn(pygame.Rect(px + 250, y, 68, 38), "+1 Min", lambda: self.adjust_time(60))
        self.add_btn(
            pygame.Rect(px + pw - 140, y, 120, 38),
            "Done & Save",
            self.close_settings,
            bg=(22, 163, 74),
        )

        if self.status_msg:
            st = self.font_ui_sm.render(self.status_msg, True, (147, 197, 253))
            self.screen.blit(st, (px + 20, py + ph - 28))

    def cycle_city(self, delta):
        idx = self.cfg.get("city_idx", 0)
        idx = 0 if idx < 0 else (idx + delta) % len(CITIES)
        self.cfg["city_idx"] = idx
        self.cached_day_key = ""
        self.status_msg = ""
        save_settings(self.cfg)

    def trigger_wifi_locate(self):
        self.status_msg = "Checking Wi-Fi location..."
        self.draw_frame()
        pygame.display.flip()
        try:
            detected = detect_location_via_wifi()
            self.cfg["custom_city"] = detected
            self.cfg["city_idx"] = -1
            self.cached_day_key = ""
            save_settings(self.cfg)
            self.status_msg = f"Saved: {detected['name']}"
        except Exception as exc:
            self.status_msg = f"Offline / Lookup failed: {exc}"

    def cycle_tick_mode(self):
        self._last_dial_draw = 0.0
        self.cfg["tick_mode_idx"] = (self.cfg.get("tick_mode_idx", 0) + 1) % len(TICK_MODES)
        save_settings(self.cfg)

    def cycle_speed(self, delta):
        self.speed_idx = (self.speed_idx + delta) % len(SPEED_PRESETS)

    def reset_to_now(self):
        self.speed_idx = 0
        self.cfg["time_offset_sec"] = 0.0
        self.sim_time_sec = time.time()
        self.cached_day_key = ""
        save_settings(self.cfg)

    def rotate_90(self):
        self.cfg["rotation"] = (self.cfg.get("rotation", 0) + 90) % 360
        save_settings(self.cfg)

    def nudge_pos(self, dx, dy):
        self.cfg["offset_x"] = self.cfg.get("offset_x", 0) + dx
        self.cfg["offset_y"] = self.cfg.get("offset_y", 0) + dy
        save_settings(self.cfg)

    def reset_pos(self):
        self.cfg["offset_x"] = 0
        self.cfg["offset_y"] = 0
        save_settings(self.cfg)

    def adjust_time(self, delta_sec):
        self.sim_time_sec += delta_sec
        self.cfg["time_offset_sec"] = self.sim_time_sec - time.time()
        self.cached_day_key = ""
        save_settings(self.cfg)

    def close_settings(self):
        self.settings_open = False
        self.status_msg = ""
        save_settings(self.cfg)

    def draw_frame(self):
        self.screen.fill(BG_COLOR)
        now_m = time.monotonic()
        if (
            self.speed_idx != 0
            or not hasattr(self, "_last_dial_draw")
            or (now_m - self._last_dial_draw) >= 15.0
            or self.cached_day_key == ""
        ):
            self.render_clock_surface()
            self._last_dial_draw = now_m

        rot = self.cfg.get("rotation", 0)
        if rot in (90, 180, 270):
            rotated = pygame.transform.rotate(self.dial_surface, -rot)
        else:
            rotated = self.dial_surface

        dest = rotated.get_rect(
            center=(
                self.screen_w // 2 + self.cfg.get("offset_x", 0),
                self.screen_h // 2 + self.cfg.get("offset_y", 0),
            )
        )
        self.screen.blit(rotated, dest)

        if self.settings_open:
            self.draw_settings_overlay()

    def run(self):
        clock = pygame.time.Clock()
        running = True

        while running:
            now_mono = time.monotonic()
            dt_real = now_mono - self.last_loop_mono
            self.last_loop_mono = now_mono

            speed_mult = SPEED_PRESETS[self.speed_idx][1]
            if speed_mult == 1.0:
                self.sim_time_sec = time.time() + float(self.cfg.get("time_offset_sec", 0.0))
            elif speed_mult > 0.0:
                self.sim_time_sec += dt_real * speed_mult

            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    running = False
                elif event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
                    if self.settings_open:
                        self.close_settings()
                    else:
                        running = False
                elif event.type == pygame.MOUSEMOTION:
                    self.last_mouse_activity = now_mono
                    pygame.mouse.set_visible(True)
                elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                    self.last_mouse_activity = now_mono
                    pygame.mouse.set_visible(True)
                    pos = event.pos

                    if self.settings_open:
                        for rect, cb in self.buttons:
                            if rect.collidepoint(pos):
                                cb()
                                break
                    else:
                        dt_click = now_mono - self.last_click_time
                        dist_sq = (pos[0] - self.last_click_pos[0]) ** 2 + (
                            pos[1] - self.last_click_pos[1]
                        ) ** 2
                        if dt_click <= 0.45 and dist_sq <= 1225:
                            self.settings_open = True
                            self.last_click_time = 0.0
                        else:
                            self.last_click_time = now_mono
                            self.last_click_pos = pos

            if self.settings_open and (now_mono - self.last_mouse_activity) >= 60.0:
                self.close_settings()

            if not self.settings_open and (now_mono - self.last_mouse_activity) >= 4.0:
                pygame.mouse.set_visible(False)

            self.draw_frame()
            pygame.display.flip()

            # 12 FPS when fast-forwarding or settings open; 1 FPS when idle at 1x Live
            target_fps = 12 if (self.settings_open or speed_mult != 1.0) else 1
            clock.tick(target_fps)

        pygame.quit()


if __name__ == "__main__":
    PrayerClockApp().run()

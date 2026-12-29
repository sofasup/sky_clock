import os
import json
import math
import datetime
from zoneinfo import ZoneInfo
import pygame
from fb_runner import FramebufferRunner


# =============================================================================
# 1. Bright Star Catalog [id, RA_hours, Dec_deg, Mag, ColorRGB] + Constellations
# =============================================================================
STARS = [
    ("betelgeuse", 5.919, 7.407, 0.45, (255, 204, 153)),
    ("rigel", 5.242, -8.202, 0.18, (207, 228, 255)),
    ("bellatrix", 5.419, 6.350, 1.64, (216, 232, 255)),
    ("saiph", 5.796, -9.670, 2.07, (216, 232, 255)),
    ("alnitak", 5.679, -1.943, 1.74, (207, 228, 255)),
    ("alnilam", 5.603, -1.202, 1.69, (207, 228, 255)),
    ("mintaka", 5.533, -0.299, 2.25, (207, 228, 255)),
    ("sirius", 6.752, -16.716, -1.46, (232, 242, 255)),
    ("adhara", 6.977, -28.972, 1.50, (207, 228, 255)),
    ("wezen", 7.140, -26.393, 1.83, (255, 244, 216)),
    ("mirzam", 6.378, -17.956, 1.98, (207, 228, 255)),
    ("procyon", 7.655, 5.225, 0.40, (255, 248, 231)),
    ("aldebaran", 4.599, 16.509, 0.87, (255, 190, 125)),
    ("elnath", 5.438, 28.608, 1.65, (216, 232, 255)),
    ("alcyone", 3.791, 24.105, 2.85, (207, 228, 255)),
    ("castor", 7.577, 31.888, 1.58, (238, 245, 255)),
    ("pollux", 7.755, 28.026, 1.16, (255, 214, 153)),
    ("alhena", 6.629, 16.399, 1.93, (238, 245, 255)),
    ("capella", 5.278, 45.998, 0.08, (255, 241, 201)),
    ("menkalinan", 5.992, 44.947, 1.90, (238, 245, 255)),
    ("dubhe", 11.062, 61.751, 1.81, (255, 217, 156)),
    ("merak", 11.031, 56.382, 2.34, (238, 245, 255)),
    ("phecda", 11.897, 53.695, 2.41, (238, 245, 255)),
    ("megrez", 12.257, 57.033, 3.32, (238, 245, 255)),
    ("alioth", 12.900, 55.960, 1.76, (238, 245, 255)),
    ("mizar", 13.399, 54.925, 2.23, (238, 245, 255)),
    ("alkaid", 13.792, 49.313, 1.85, (216, 232, 255)),
    ("schedar", 0.675, 56.537, 2.24, (255, 214, 153)),
    ("caph", 0.153, 59.150, 2.28, (255, 247, 223)),
    ("gamma_cas", 0.945, 60.717, 2.15, (207, 228, 255)),
    ("ruchbah", 1.430, 60.235, 2.68, (238, 245, 255)),
    ("segin", 1.907, 63.670, 3.35, (207, 228, 255)),
    ("polaris", 2.530, 89.264, 1.97, (255, 244, 210)),
    ("kochab", 14.845, 74.156, 2.07, (255, 204, 136)),
    ("regulus", 10.139, 11.967, 1.36, (216, 232, 255)),
    ("denebola", 11.818, 14.572, 2.14, (238, 245, 255)),
    ("algieba", 10.333, 19.842, 2.01, (255, 214, 153)),
    ("zosma", 11.235, 20.524, 2.56, (238, 245, 255)),
    ("spica", 13.420, -11.161, 0.98, (207, 228, 255)),
    ("arcturus", 14.261, 19.182, -0.05, (255, 198, 128)),
    ("izar", 14.750, 27.074, 2.35, (255, 214, 153)),
    ("vega", 18.616, 38.784, 0.03, (228, 240, 255)),
    ("deneb", 20.690, 45.280, 1.25, (238, 245, 255)),
    ("sadr", 20.370, 40.257, 2.23, (255, 244, 216)),
    ("albireo", 19.512, 27.960, 3.05, (255, 217, 156)),
    ("gienah_cyg", 20.770, 33.970, 2.48, (255, 217, 156)),
    ("delta_cyg", 19.750, 45.131, 2.86, (238, 245, 255)),
    ("altair", 19.846, 8.868, 0.76, (238, 245, 255)),
    ("tarazed", 19.771, 10.613, 2.72, (255, 204, 136)),
    ("antares", 16.490, -26.432, 1.06, (255, 158, 109)),
    ("shaula", 17.560, -37.104, 1.62, (207, 228, 255)),
    ("sargas", 17.622, -42.998, 1.86, (255, 244, 216)),
    ("dschubba", 16.006, -22.622, 2.29, (207, 228, 255)),
    ("graffias", 16.091, -19.805, 2.56, (207, 228, 255)),
    ("kaus_australis", 18.403, -34.384, 1.79, (216, 232, 255)),
    ("nunki", 18.921, -26.297, 2.05, (207, 228, 255)),
    ("markab", 23.079, 15.205, 2.49, (216, 232, 255)),
    ("scheat", 23.063, 28.083, 2.44, (255, 184, 112)),
    ("algenib", 0.220, 15.184, 2.83, (207, 228, 255)),
    ("alpheratz", 0.140, 29.091, 2.07, (216, 232, 255)),
    ("mirach", 1.163, 35.621, 2.07, (255, 184, 112)),
    ("almach", 2.065, 42.330, 2.10, (255, 214, 153)),
    ("mirfak", 3.405, 49.861, 1.79, (255, 244, 216)),
    ("algol", 3.136, 40.956, 2.12, (216, 232, 255)),
    ("fomalhaut", 22.961, -29.622, 1.17, (238, 245, 255)),
    ("achernar", 1.629, -57.237, 0.45, (207, 228, 255)),
    ("canopus", 6.399, -52.696, -0.62, (255, 247, 223)),
    ("alpha_cen", 14.660, -60.834, -0.01, (255, 241, 201)),
    ("hadar", 14.064, -60.373, 0.61, (207, 228, 255)),
    ("acrux", 12.443, -63.099, 0.77, (207, 228, 255)),
    ("mimosa", 12.795, -59.689, 1.25, (207, 228, 255)),
]

CONSTELLATION_LINES = [
    ("betelgeuse", "bellatrix"), ("bellatrix", "mintaka"), ("mintaka", "alnilam"),
    ("alnilam", "alnitak"), ("alnitak", "betelgeuse"), ("mintaka", "rigel"),
    ("alnitak", "saiph"), ("rigel", "saiph"),
    ("sirius", "mirzam"), ("sirius", "wezen"), ("wezen", "adhara"),
    ("dubhe", "merak"), ("merak", "phecda"), ("phecda", "megrez"),
    ("megrez", "dubhe"), ("megrez", "alioth"), ("alioth", "mizar"), ("mizar", "alkaid"),
    ("caph", "schedar"), ("schedar", "gamma_cas"), ("gamma_cas", "ruchbah"), ("ruchbah", "segin"),
    ("regulus", "algieba"), ("algieba", "zosma"), ("zosma", "denebola"), ("denebola", "regulus"),
    ("deneb", "sadr"), ("sadr", "albireo"), ("gienah_cyg", "sadr"), ("sadr", "delta_cyg"),
    ("vega", "deneb"), ("deneb", "altair"), ("altair", "vega"),
    ("graffias", "dschubba"), ("dschubba", "antares"), ("antares", "shaula"),
    ("markab", "scheat"), ("scheat", "alpheratz"), ("alpheratz", "algenib"), ("algenib", "markab"),
]

OFFLINE_CITIES = [
    {"name": "Richardson, TX", "lat": 32.9483, "lon": -96.7299, "tz": "America/Chicago"},
    {"name": "Dallas, TX", "lat": 32.7767, "lon": -96.7970, "tz": "America/Chicago"},
    {"name": "Houston, TX", "lat": 29.7604, "lon": -95.3698, "tz": "America/Chicago"},
    {"name": "Austin, TX", "lat": 30.2672, "lon": -97.7431, "tz": "America/Chicago"},
    {"name": "Fullerton, CA", "lat": 33.8704, "lon": -117.9242, "tz": "America/Los_Angeles"},
    {"name": "Los Angeles, CA", "lat": 34.0522, "lon": -118.2437, "tz": "America/Los_Angeles"},
    {"name": "San Francisco, CA", "lat": 37.7749, "lon": -122.4194, "tz": "America/Los_Angeles"},
    {"name": "Seattle, WA", "lat": 47.6062, "lon": -122.3321, "tz": "America/Los_Angeles"},
    {"name": "Chicago, IL", "lat": 41.8781, "lon": -87.6298, "tz": "America/Chicago"},
    {"name": "New York, NY", "lat": 40.7128, "lon": -74.0060, "tz": "America/New_York"},
    {"name": "Washington, DC", "lat": 38.9072, "lon": -77.0369, "tz": "America/New_York"},
    {"name": "London, UK", "lat": 51.5072, "lon": -0.1276, "tz": "Europe/London"},
    {"name": "Paris, France", "lat": 48.8566, "lon": 2.3522, "tz": "Europe/Paris"},
    {"name": "Istanbul, Turkey", "lat": 41.0082, "lon": 28.9784, "tz": "Europe/Istanbul"},
    {"name": "Mecca, Saudi Arabia", "lat": 21.4225, "lon": 39.8262, "tz": "Asia/Riyadh"},
    {"name": "Medina, Saudi Arabia", "lat": 24.4672, "lon": 39.6024, "tz": "Asia/Riyadh"},
    {"name": "Riyadh, Saudi Arabia", "lat": 24.7136, "lon": 46.6753, "tz": "Asia/Riyadh"},
    {"name": "Dubai, UAE", "lat": 25.2048, "lon": 55.2708, "tz": "Asia/Dubai"},
    {"name": "Cairo, Egypt", "lat": 30.0444, "lon": 31.2357, "tz": "Africa/Cairo"},
    {"name": "Karachi, Pakistan", "lat": 24.8607, "lon": 67.0011, "tz": "Asia/Karachi"},
    {"name": "New Delhi, India", "lat": 28.6139, "lon": 77.2090, "tz": "Asia/Kolkata"},
    {"name": "Tokyo, Japan", "lat": 35.6762, "lon": 139.6503, "tz": "Asia/Tokyo"},
    {"name": "Sydney, Australia", "lat": -33.8688, "lon": 151.2093, "tz": "Australia/Sydney"},
]

DAY_HOURS_ARABIC = [
    ("الشُّرُوق", "Al-Shuruq"),
    ("البُكُور", "Al-Bukur"),
    ("الغُدْوَة", "Al-Ghudwah"),
    ("الضُّحَى", "Al-Duha"),
    ("الهَاجِرَة", "Al-Hajirah"),
    ("الظَّهِيرَة", "Al-Dhahirah"),
    ("الرَّوَاح", "Al-Rawah"),
    ("العَصْر", "Al-'Asr"),
    ("القَصْر", "Al-Qasr"),
    ("الأَصِيل", "Al-Asil"),
    ("العَشِيّ", "Al-'Ashiyy"),
    ("الغُرُوب", "Al-Ghurub"),
]

NIGHT_HOURS_ARABIC = [
    ("الشَّفَق", "Al-Shafaq"),
    ("الغَسَق", "Al-Ghassaq"),
    ("العَتَمَة", "Al-'Atamah"),
    ("السُّدْفَة", "Al-Sudfah"),
    ("الفَحْمَة", "Al-Fahmah"),
    ("الزُّلَّة", "Al-Zullah"),
    ("الزُّلْفَة", "Al-Zulfah"),
    ("البُهْرَة", "Al-Buhrah"),
    ("السَّحَر", "Al-Sahar"),
    ("الفَجْر", "Al-Fajr"),
    ("الصُّبْح", "Al-Subh"),
    ("الصَّبَاح", "Al-Sabah"),
]

HIJRI_MONTHS = [
    "Muharram", "Safar", "Rabi' al-Awwal", "Rabi' al-Thani",
    "Jumada al-Ula", "Jumada al-Akhirah", "Rajab", "Sha'ban",
    "Ramadan", "Shawwal", "Dhu al-Qa'dah", "Dhu al-Hijjah",
]


def gregorian_to_hijri_str(dt_local):
    # Pure offline Kuwaiti / Tabular Islamic calendar calculation
    y, m, d = dt_local.year, dt_local.month, dt_local.day
    if m < 3:
        y -= 1
        m += 12
    a = y // 100
    b = 2 - a + (a // 4)
    jd = int(365.25 * (y + 4716)) + int(30.6001 * (m + 1)) + d + b - 1524
    l = jd - 1948440 + 10632
    n = (l - 1) // 10631
    l = l - 10631 * n + 354
    j = ((10985 - l) // 5316) * ((50 * l) // 17719) + (l // 5670) * ((43 * l) // 15238)
    l = l - ((30 - j) // 15) * ((17719 * j) // 50) - (j // 16) * ((15238 * j) // 43) + 29
    hm = (24 * l) // 709
    hd = l - (709 * hm) // 24
    hy = 30 * n + j - 30
    month_name = HIJRI_MONTHS[max(0, min(11, hm - 1))]
    return f"{hd} {month_name} {hy} AH"


# =============================================================================
# 2. Pure-Python Astronomical Engine (Sun, Moon, Stars)
# =============================================================================
RAD = math.pi / 180.0
DAY_SEC = 86400.0
J1970 = 2440588.0
J2000 = 2451545.0
OBLIQUITY = RAD * 23.4397


def to_julian(dt_utc):
    return dt_utc.timestamp() / DAY_SEC - 0.5 + J1970


def from_julian(j):
    return datetime.datetime.fromtimestamp((j + 0.5 - J1970) * DAY_SEC, tz=datetime.timezone.utc)


def to_days(dt_utc):
    return to_julian(dt_utc) - J2000


def right_ascension(l, b):
    return math.atan2(math.sin(l) * math.cos(OBLIQUITY) - math.tan(b) * math.sin(OBLIQUITY), math.cos(l))


def declination(l, b):
    return math.asin(math.sin(b) * math.cos(OBLIQUITY) + math.cos(b) * math.sin(OBLIQUITY) * math.sin(l))


def azimuth(H, phi, dec):
    return math.atan2(math.sin(H), math.cos(H) * math.sin(phi) - math.tan(dec) * math.cos(phi))


def altitude(H, phi, dec):
    return math.asin(math.sin(phi) * math.sin(dec) + math.cos(phi) * math.cos(dec) * math.cos(H))


def sidereal_time(d, lw):
    return RAD * (280.16 + 360.9856235 * d) - lw


def solar_mean_anomaly(d):
    return RAD * (357.5291 + 0.98560028 * d)


def ecliptic_longitude(M):
    C = RAD * (1.9148 * math.sin(M) + 0.02 * math.sin(2 * M) + 0.0003 * math.sin(3 * M))
    P = RAD * 102.9372
    return M + C + P + math.pi


def sun_coords(d):
    M = solar_mean_anomaly(d)
    L = ecliptic_longitude(M)
    return declination(L, 0.0), right_ascension(L, 0.0)


def get_sun_position(dt_utc, lat, lon):
    lw = RAD * -lon
    phi = RAD * lat
    d = to_days(dt_utc)
    dec, ra = sun_coords(d)
    H = sidereal_time(d, lw) - ra
    return azimuth(H, phi, dec), altitude(H, phi, dec)


def get_sun_times(dt_utc, lat, lon):
    lw = RAD * -lon
    phi = RAD * lat
    d = to_days(dt_utc)
    J0 = 0.0009
    n = round(d - J0 - lw / (2 * math.pi))
    ds = J0 + lw / (2 * math.pi) + n
    M = solar_mean_anomaly(ds)
    L = ecliptic_longitude(M)
    dec = declination(L, 0.0)
    Jnoon = J2000 + ds + 0.0053 * math.sin(M) - 0.0069 * math.sin(2 * L)

    def calc_pair(angle_deg):
        h0 = angle_deg * RAD
        cos_w = (math.sin(h0) - math.sin(phi) * math.sin(dec)) / (math.cos(phi) * math.cos(dec))
        cos_w = max(-1.0, min(1.0, cos_w))
        w = math.acos(cos_w)
        a = J0 + (w + lw) / (2 * math.pi) + n
        Jset = J2000 + a + 0.0053 * math.sin(M) - 0.0069 * math.sin(2 * L)
        Jrise = Jnoon - (Jset - Jnoon)
        return from_julian(Jrise), from_julian(Jset)

    sunrise, sunset = calc_pair(-0.833)
    fajr, isha = calc_pair(-15.0)
    return {
        "solarNoon": from_julian(Jnoon),
        "sunrise": sunrise,
        "sunset": sunset,
        "fajr": fajr,
        "isha": isha,
    }


def compute_asr_time(solar_noon, lat, lon):
    _, noon_alt = get_sun_position(solar_noon, lat, lon)
    noon_alt = max(noon_alt, 0.01)
    target_alt = math.atan(1.0 / (1.0 + 1.0 / math.tan(noon_alt)))
    for mins in range(1, 361):
        test_dt = solar_noon + datetime.timedelta(minutes=mins)
        _, alt = get_sun_position(test_dt, lat, lon)
        if alt <= target_alt:
            return test_dt
    return solar_noon + datetime.timedelta(hours=3)


def moon_coords(d):
    L = RAD * (218.316 + 13.176396 * d)
    M = RAD * (134.963 + 13.064993 * d)
    F = RAD * (93.272 + 13.229350 * d)
    l = L + RAD * 6.289 * math.sin(M)
    b = RAD * 5.128 * math.sin(F)
    dt = 385001.0 - 20905.0 * math.cos(M)
    return right_ascension(l, b), declination(l, b), dt


def get_moon_position(dt_utc, lat, lon):
    lw = RAD * -lon
    phi = RAD * lat
    d = to_days(dt_utc)
    ra, dec, _ = moon_coords(d)
    H = sidereal_time(d, lw) - ra
    h = altitude(H, phi, dec)
    h += RAD * 0.017 / math.tan(h + RAD * 10.26 / (h + RAD * 5.10))
    return azimuth(H, phi, dec), h


def get_moon_elongation_angle(dt_utc):
    d = to_days(dt_utc)
    _, s_ra = sun_coords(d)
    m_ra, _, _ = moon_coords(d)
    return m_ra - s_ra


def get_moon_illumination(dt_utc):
    d = to_days(dt_utc)
    s_dec, s_ra = sun_coords(d)
    m_ra, m_dec, m_dist = moon_coords(d)
    sdist = 149598000.0
    cos_phi = math.sin(s_dec) * math.sin(m_dec) + math.cos(s_dec) * math.cos(m_dec) * math.cos(s_ra - m_ra)
    phi = math.acos(max(-1.0, min(1.0, cos_phi)))
    inc = math.atan2(sdist * math.sin(phi), m_dist - sdist * math.cos(phi))
    angle = math.atan2(
        math.cos(s_dec) * math.sin(s_ra - m_ra),
        math.sin(s_dec) * math.cos(m_dec) - math.cos(s_dec) * math.sin(m_dec) * math.cos(s_ra - m_ra),
    )
    fraction = (1.0 + math.cos(inc)) / 2.0
    phase = 0.5 + 0.5 * inc * (-1.0 if angle < 0 else 1.0) / math.pi
    return fraction, phase


def get_star_horizontal(ra_hours, dec_deg, dt_utc, lat, lon):
    lw = RAD * -lon
    phi = RAD * lat
    d = to_days(dt_utc)
    ra = ra_hours * 15.0 * RAD
    dec = dec_deg * RAD
    H = sidereal_time(d, lw) - ra
    return altitude(H, phi, dec), azimuth(H, phi, dec)


def get_star_transit_dt(ra_hours, solar_midnight_utc, lon):
    lw = RAD * -lon
    d0 = to_days(solar_midnight_utc)
    lst0 = sidereal_time(d0, lw)
    ra = ra_hours * 15.0 * RAD
    diff = (ra - lst0) % (2 * math.pi)
    if diff > math.pi:
        diff -= 2 * math.pi
    if diff < -math.pi:
        diff += 2 * math.pi
    delta_hours = (diff / (2 * math.pi)) * 23.9344696
    return solar_midnight_utc + datetime.timedelta(hours=delta_hours)
SETTINGS_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "settings.json")


class PrayerClockApp:
    def __init__(self, width=1920, height=1080):
        self.width = width
        self.height = height

        # Default settings matching web app
        self.settings = {
            "city_idx": 0,
            "custom_city": None,
            "theme": "light",         # "light" | "dark"
            "tick_mode": "standard",  # "standard" | "seasonal_plain" | "seasonal_arabic" | "seasonal_time"
            "moon_mode": "clock_time",# "clock_time" | "elongation"
            "star_mode": "transit",   # "off" | "transit" | "live"
        }
        self._load_settings()

        # Modal UI state (opened via double-click anywhere; closed via Done button)
        self.settings_open = False
        self.ui_rects = {}
        self.typing_coords = False
        self.coord_buffer = ""

        # Preload fonts
        self.font_time_big = pygame.font.SysFont("dejavusans", 62, bold=True)
        self.font_dates = pygame.font.SysFont("dejavusans", 24, bold=True)
        self.font_loc = pygame.font.SysFont("dejavusans", 22, bold=False)

        # Prayer name & time fonts scaled cleanly to 1080p (matching 24px / 20px web proportions)
        self.font_prayer_name = pygame.font.SysFont("dejavusans", 32, bold=True)
        self.font_prayer_time = pygame.font.SysFont("dejavusans", 26, bold=True)

        self.font_dial_time = pygame.font.SysFont("dejavusans", 15, bold=True)
        self.font_dial_arabic = self._load_arabic_font(20)

        self.font_modal_title = pygame.font.SysFont("dejavusans", 30, bold=True)
        self.font_modal_label = pygame.font.SysFont("dejavusans", 22, bold=True)
        self.font_modal_val = pygame.font.SysFont("dejavusans", 21, bold=True)
        self.font_modal_hint = pygame.font.SysFont("dejavusans", 17, bold=False)

    def _load_arabic_font(self, size):
        for name in ("dejavusans", "notosansarabic", "amiri", "freesans"):
            f = pygame.font.SysFont(name, size, bold=True)
            if f:
                return f
        return pygame.font.SysFont(None, size)

    def _load_settings(self):
        if os.path.exists(SETTINGS_PATH):
            try:
                with open(SETTINGS_PATH, "r", encoding="utf-8") as f:
                    data = json.load(f)
                self.settings.update(data)
            except Exception:
                pass

    def _save_settings(self):
        try:
            with open(SETTINGS_PATH, "w", encoding="utf-8") as f:
                json.dump(self.settings, f, indent=2)
        except Exception:
            pass

    def get_location(self):
        if self.settings.get("custom_city"):
            return self.settings["custom_city"]
        idx = self.settings.get("city_idx", 0) % len(OFFLINE_CITIES)
        return OFFLINE_CITIES[idx]

    @staticmethod
    def hours_to_angle(hours_decimal):
        return -math.pi / 2.0 + ((hours_decimal - 12.0) / 24.0) * (2.0 * math.pi)

    def dt_to_angle(self, dt_utc, tz):
        local_dt = dt_utc.astimezone(tz)
        h_dec = local_dt.hour + local_dt.minute / 60.0 + local_dt.second / 3600.0
        return self.hours_to_angle(h_dec)

    @staticmethod
    def format_time(dt_utc, tz):
        local_dt = dt_utc.astimezone(tz)
        return local_dt.strftime("%-I:%M %p")

    def _draw_aa_pie(self, surf, cx, cy, r, a_start, a_end, color, alpha=230):
        # Smooth polygon wedge on alpha surface
        while a_end < a_start:
            a_end += 2.0 * math.pi
        span = a_end - a_start
        if span <= 0.001:
            return
        steps = max(12, int(span * 45))
        pts = [(cx, cy)]
        for i in range(steps + 1):
            ang = a_start + (i / steps) * span
            pts.append((cx + r * math.cos(ang), cy + r * math.sin(ang)))
        layer = pygame.Surface((self.width, self.height), pygame.SRCALPHA)
        pygame.draw.polygon(layer, (*color, alpha), pts)
        surf.blit(layer, (0, 0))

    def _draw_tick_mark(self, surf, cx, cy, r, angle, is_major, stroke_color):
        inner_r = r * (0.942 if is_major else 0.964)
        lw = 4 if is_major else 2
        x1, y1 = cx + inner_r * math.cos(angle), cy + inner_r * math.sin(angle)
        x2, y2 = cx + r * math.cos(angle), cy + r * math.sin(angle)
        pygame.draw.line(surf, (15, 23, 42), (x1, y1), (x2, y2), lw + 2)
        pygame.draw.line(surf, stroke_color, (x1, y1), (x2, y2), lw)

    def _draw_radial_label(self, surf, cx, cy, r, angle, text, is_daylight, font_obj):
        label_r = r * 0.855
        lx = cx + label_r * math.cos(angle)
        ly = cy + label_r * math.sin(angle)

        deg = -math.degrees(angle)
        if math.cos(angle) < 0:
            deg += 180.0

        fg = (15, 23, 42) if is_daylight else (248, 250, 252)
        bg = (255, 255, 255) if is_daylight else (11, 15, 25)

        txt_bg = font_obj.render(text, True, bg)
        txt_fg = font_obj.render(text, True, fg)
        rot_bg = pygame.transform.rotozoom(txt_bg, deg, 1.0)
        rot_fg = pygame.transform.rotozoom(txt_fg, deg, 1.0)

        rect_bg = rot_bg.get_rect(center=(int(lx + 1), int(ly + 1)))
        rect_fg = rot_fg.get_rect(center=(int(lx), int(ly)))
        surf.blit(rot_bg, rect_bg)
        surf.blit(rot_fg, rect_fg)

    def _draw_night_starscape(self, surf, cx, cy, r, star_mode, now_utc, times, lat, lon, tz, has_inner_labels):
        if star_mode == "off":
            return

        max_star_r = r * (0.77 if has_inner_labels else 0.92)
        min_star_r = r * 0.16
        isha_ang = self.dt_to_angle(times["isha"], tz)
        fajr_ang = self.dt_to_angle(times["fajr"], tz)

        # Render starfield onto an SRCALPHA layer masked strictly to the Isha -> Fajr sector
        star_layer = pygame.Surface((self.width, self.height), pygame.SRCALPHA)
        mask_layer = pygame.Surface((self.width, self.height), pygame.SRCALPHA)

        a0 = isha_ang
        a1 = fajr_ang
        while a1 < a0:
            a1 += 2.0 * math.pi
        span = a1 - a0
        steps = max(16, int(span * 45))
        wedge_pts = [(cx, cy)]
        for i in range(steps + 1):
            ang = a0 + (i / steps) * span
            wedge_pts.append((cx + max_star_r * math.cos(ang), cy + max_star_r * math.sin(ang)))
        pygame.draw.polygon(mask_layer, (255, 255, 255, 255), wedge_pts)

        projected = {}
        if star_mode == "transit":
            solar_midnight = times["solarNoon"] + datetime.timedelta(hours=12)
            for star_id, ra_h, dec_deg, mag, color in STARS:
                max_alt_deg = 90.0 - abs(lat - dec_deg)
                if max_alt_deg <= 3.0:
                    continue
                transit_dt = get_star_transit_dt(ra_h, solar_midnight, lon)
                ang = self.dt_to_angle(transit_dt, tz)
                alt_norm = max(0.0, min(1.0, max_alt_deg / 90.0))
                rad_px = max_star_r - alt_norm * (max_star_r - min_star_r)
                projected[star_id] = (cx + rad_px * math.cos(ang), cy + rad_px * math.sin(ang), mag, color)
        elif star_mode == "live":
            for star_id, ra_h, dec_deg, mag, color in STARS:
                alt_rad, az_rad = get_star_horizontal(ra_h, dec_deg, now_utc, lat, lon)
                if alt_rad <= 0.03:
                    continue
                az_norm = max(-0.15, min(1.15, (az_rad + math.pi / 2.0) / math.pi))
                ang = a0 + az_norm * span
                alt_deg = math.degrees(alt_rad)
                alt_norm = max(0.0, min(1.0, alt_deg / 90.0))
                rad_px = max_star_r - alt_norm * (max_star_r - min_star_r)
                projected[star_id] = (cx + rad_px * math.cos(ang), cy + rad_px * math.sin(ang), mag, color)

        # Faint constellation stick-figure lines
        for id_a, id_b in CONSTELLATION_LINES:
            if id_a not in projected or id_b not in projected:
                continue
            ax, ay, _, _ = projected[id_a]
            bx, by, _, _ = projected[id_b]
            if math.hypot(ax - bx, ay - by) > r * 0.65:
                continue
            pygame.draw.line(star_layer, (148, 163, 184, 65), (int(ax), int(ay)), (int(bx), int(by)), 1)

        # Bright stars sized by magnitude
        for sx, sy, mag, color in projected.values():
            rad_star = max(1.5, 4.4 - mag * 0.72)
            if mag < 1.2:
                pygame.draw.circle(star_layer, (226, 232, 240, 42), (int(sx), int(sy)), int(rad_star * 2.3))
            pygame.draw.circle(star_layer, (*color, 245), (int(sx), int(sy)), max(1, int(round(rad_star))))

        star_layer.blit(mask_layer, (0, 0), special_flags=pygame.BLEND_RGBA_MULT)
        surf.blit(star_layer, (0, 0))

    def _draw_realistic_moon(self, surf, x, y, radius, fraction, phase, is_daytime, sun_angle, alpha_mult=1.0):
        # Sky-Adaptive Daytime Ghost + Lunar Maria Moon rotated toward Sun hand
        size = int(radius * 2.6)
        mid = size // 2
        moon_surf = pygame.Surface((size, size), pygame.SRCALPHA)

        # 1. Base disc: translucent in daytime (sky shows through unlit half), dark slate at night
        base_rgba = (30, 41, 59, 36) if is_daytime else (22, 32, 51, 245)
        pygame.draw.circle(moon_surf, base_rgba, (mid, mid), int(radius))

        # 2. Lit lunar phase polygon
        lit_surf = pygame.Surface((size, size), pygame.SRCALPHA)
        is_waxing = phase <= 0.5
        steps = 60
        pts = []
        for i in range(steps + 1):
            theta = -math.pi / 2.0 + (i / steps) * math.pi
            px = mid + (1 if is_waxing else -1) * radius * math.cos(theta)
            py = mid + radius * math.sin(theta)
            pts.append((px, py))
        k = 1.0 - 2.0 * fraction
        for i in range(steps, -1, -1):
            theta = -math.pi / 2.0 + (i / steps) * math.pi
            px = mid + (1 if is_waxing else -1) * (radius * k) * math.cos(theta)
            py = mid + radius * math.sin(theta)
            pts.append((px, py))

        if len(pts) >= 3:
            pygame.draw.polygon(lit_surf, (255, 255, 255, 255), pts)

            # Subtle lunar maria patches clipped onto lit phase
            maria_surf = pygame.Surface((size, size), pygame.SRCALPHA)
            pygame.draw.ellipse(
                maria_surf, (148, 163, 184, 90),
                pygame.Rect(mid - radius * 0.54, mid - radius * 0.47, radius * 0.64, radius * 0.44)
            )
            pygame.draw.ellipse(
                maria_surf, (148, 163, 184, 85),
                pygame.Rect(mid - radius * 0.06, mid - radius * 0.40, radius * 0.48, radius * 0.56)
            )
            pygame.draw.ellipse(
                maria_surf, (148, 163, 184, 80),
                pygame.Rect(mid - radius * 0.33, mid + radius * 0.12, radius * 0.56, radius * 0.32)
            )
            lit_surf.blit(maria_surf, (0, 0), special_flags=pygame.BLEND_RGBA_MIN)
            moon_surf.blit(lit_surf, (0, 0))

        # 3. Crisp outline
        rim_color = (51, 65, 85, 255) if is_daytime else (203, 213, 225, 255)
        pygame.draw.circle(moon_surf, rim_color, (mid, mid), int(radius), 2)

        # Rotate lit limb toward Sun direction on dial
        rot_deg = -math.degrees(sun_angle + math.pi)
        rotated = pygame.transform.rotozoom(moon_surf, rot_deg, 1.0)
        if alpha_mult < 1.0:
            rotated.set_alpha(int(255 * alpha_mult))
        rect = rotated.get_rect(center=(int(x), int(y)))
        surf.blit(rotated, rect)

    def _draw_prayer_label(self, surf, cx, cy, r, angle, title, time_str, is_dark):
        vertical_factor = abs(math.sin(angle))
        label_r = r + 76 - vertical_factor * 22
        lx = cx + label_r * math.cos(angle)
        ly = cy + label_r * math.sin(angle)

        title_color = (255, 255, 255) if is_dark else (15, 23, 42)
        time_color = (226, 232, 240) if is_dark else (51, 65, 85)

        t_surf = self.font_prayer_name.render(title, True, title_color)
        m_surf = self.font_prayer_time.render(time_str, True, time_color)

        surf.blit(t_surf, t_surf.get_rect(center=(int(lx), int(ly - 18))))
        surf.blit(m_surf, m_surf.get_rect(center=(int(lx), int(ly + 18))))

    def draw(self, surf):
        loc = self.get_location()
        lat, lon, tz_name, loc_name = loc["lat"], loc["lon"], loc["tz"], loc["name"]
        tz = ZoneInfo(tz_name)
        now_utc = datetime.datetime.now(datetime.timezone.utc)
        now_local = now_utc.astimezone(tz)

        is_dark = self.settings["theme"] == "dark"
        tick_mode = self.settings["tick_mode"]
        moon_mode = self.settings["moon_mode"]
        star_mode = self.settings["star_mode"]
        is_seasonal = tick_mode.startswith("seasonal_")
        has_inner_labels = tick_mode in ("seasonal_arabic", "seasonal_time")

        # Background
        bg_color = (11, 15, 25) if is_dark else (214, 209, 196)  # #0B0F19 vs #D6D1C4
        surf.fill(bg_color)

        # Reference solar mid-days
        ref_midday = datetime.datetime(
            now_local.year, now_local.month, now_local.day, 12, 0, 0, tzinfo=datetime.timezone.utc
        ) - datetime.timedelta(seconds=lon * 240.0)
        prev_midday = ref_midday - datetime.timedelta(days=1)
        next_midday = ref_midday + datetime.timedelta(days=1)

        times = get_sun_times(ref_midday, lat, lon)
        prev_times = get_sun_times(prev_midday, lat, lon)
        next_times = get_sun_times(next_midday, lat, lon)
        asr_time = compute_asr_time(times["solarNoon"], lat, lon)

        _, moon_alt = get_moon_position(now_utc, lat, lon)
        moon_frac, moon_phase = get_moon_illumination(now_utc)
        is_moon_above = moon_alt > 0.0

        # Dial geometry centered below the 3-line header
        cx = self.width // 2
        cy = 605
        r = 385

        # 1. Night base circle + starscape
        pygame.draw.circle(surf, (17, 24, 39), (cx, cy), r)
        self._draw_night_starscape(surf, cx, cy, r, star_mode, now_utc, times, lat, lon, tz, has_inner_labels)

        # 2. Sky prayer wedges + balanced outer labels
        wedges = [
            (times["fajr"], times["sunrise"], (135, 206, 250), "Fajr"),
            (times["sunrise"], times["solarNoon"], (255, 250, 205), "Sunrise"),
            (times["solarNoon"], asr_time, (255, 215, 0), "Dhuhr"),
            (asr_time, times["sunset"], (255, 179, 71), "Asr"),
            (times["sunset"], times["isha"], (30, 58, 138), "Maghrib"),
        ]
        for start_dt, end_dt, color, label in wedges:
            a_s = self.dt_to_angle(start_dt, tz)
            a_e = self.dt_to_angle(end_dt, tz)
            self._draw_aa_pie(surf, cx, cy, r, a_s, a_e, color, alpha=230)
            self._draw_prayer_label(surf, cx, cy, r, a_s, label, self.format_time(start_dt, tz), is_dark)

        isha_ang = self.dt_to_angle(times["isha"], tz)
        self._draw_prayer_label(surf, cx, cy, r, isha_ang, "Isha", self.format_time(times["isha"], tz), is_dark)

        # 3. Outer rim & perimeter ticks
        rim_color = (229, 231, 235) if is_dark else (71, 85, 105)
        pygame.draw.circle(surf, rim_color, (cx, cy), r, 3)

        active_arabic_hour = None
        if is_seasonal:
            day_start = times["sunrise"]
            day_end = times["sunset"]
            next_sunrise = next_times["sunrise"]
            day_step = (day_end - day_start) / 12.0
            night_step = (next_sunrise - day_end) / 12.0

            for i in range(12):
                t_dt = day_start + day_step * i
                t_ang = self.dt_to_angle(t_dt, tz)
                self._draw_tick_mark(surf, cx, cy, r, t_ang, i % 3 == 0, (253, 224, 71))
                if tick_mode == "seasonal_arabic":
                    m_ang = self.dt_to_angle(day_start + day_step * (i + 0.5), tz)
                    self._draw_radial_label(surf, cx, cy, r, m_ang, DAY_HOURS_ARABIC[i][0], True, self.font_dial_arabic)
                elif tick_mode == "seasonal_time":
                    self._draw_radial_label(surf, cx, cy, r, t_ang, self.format_time(t_dt, tz), True, self.font_dial_time)

            for i in range(12):
                t_dt = day_end + night_step * i
                t_ang = self.dt_to_angle(t_dt, tz)
                self._draw_tick_mark(surf, cx, cy, r, t_ang, i % 3 == 0, (147, 197, 253))
                if tick_mode == "seasonal_arabic":
                    m_ang = self.dt_to_angle(day_end + night_step * (i + 0.5), tz)
                    self._draw_radial_label(surf, cx, cy, r, m_ang, NIGHT_HOURS_ARABIC[i][0], False, self.font_dial_arabic)
                elif tick_mode == "seasonal_time":
                    self._draw_radial_label(surf, cx, cy, r, t_ang, self.format_time(t_dt, tz), False, self.font_dial_time)

            if day_start <= now_utc < day_end:
                idx = min(11, int((now_utc - day_start) / day_step))
                active_arabic_hour = DAY_HOURS_ARABIC[idx]
            elif day_end <= now_utc < next_sunrise:
                idx = min(11, int((now_utc - day_end) / night_step))
                active_arabic_hour = NIGHT_HOURS_ARABIC[idx]
            elif now_utc < day_start:
                prev_night_step = (day_start - prev_times["sunset"]) / 12.0
                idx = max(0, min(11, int((now_utc - prev_times["sunset"]) / prev_night_step)))
                active_arabic_hour = NIGHT_HOURS_ARABIC[idx]
        else:
            for h in range(24):
                self._draw_tick_mark(surf, cx, cy, r, self.hours_to_angle(h), h % 3 == 0, (248, 250, 252))

        # 4. Sun hand & Sun icon (only between Fajr and Isha)
        is_sun_visible = times["fajr"] <= now_utc <= times["isha"]
        sun_orbit_r = r * (0.72 if has_inner_labels else 0.85)
        hand_len = sun_orbit_r if is_sun_visible else r * (0.77 if has_inner_labels else 0.94)
        sun_ang = self.dt_to_angle(now_utc, tz)

        pygame.draw.line(
            surf, (217, 119, 6),
            (cx, cy),
            (int(cx + hand_len * math.cos(sun_ang)), int(cy + hand_len * math.sin(sun_ang))),
            5,
        )

        if is_sun_visible:
            sx = cx + sun_orbit_r * math.cos(sun_ang)
            sy = cy + sun_orbit_r * math.sin(sun_ang)
            glow = pygame.Surface((int(r * 0.22), int(r * 0.22)), pygame.SRCALPHA)
            gmid = glow.get_width() // 2
            pygame.draw.circle(glow, (253, 224, 71, 95), (gmid, gmid), int(r * 0.088))
            surf.blit(glow, glow.get_rect(center=(int(sx), int(sy))))

            pygame.draw.circle(surf, (245, 158, 11), (int(sx), int(sy)), int(r * 0.066))
            pygame.draw.circle(surf, (180, 83, 9), (int(sx), int(sy)), int(r * 0.066), 3)

        # 5. Sky-Adaptive Realistic Moon Icon
        moon_orbit_r = r * 0.46
        moon_r = r * 0.058
        if moon_mode == "clock_time":
            if is_moon_above:
                mx = cx + moon_orbit_r * math.cos(sun_ang)
                my = cy + moon_orbit_r * math.sin(sun_ang)
                self._draw_realistic_moon(surf, mx, my, moon_r, moon_frac, moon_phase, is_sun_visible, sun_ang, 1.0)
        elif moon_mode == "elongation":
            elong_ang = sun_ang + get_moon_elongation_angle(now_utc)
            mx = cx + moon_orbit_r * math.cos(elong_ang)
            my = cy + moon_orbit_r * math.sin(elong_ang)
            self._draw_realistic_moon(
                surf, mx, my, moon_r, moon_frac, moon_phase, is_sun_visible, sun_ang,
                1.0 if is_moon_above else 0.35
            )

        # 6. Center Earth icon
        earth_r = int(r * 0.042)
        pygame.draw.circle(surf, (37, 99, 235), (cx, cy), earth_r)
        pygame.draw.circle(surf, (191, 219, 254), (cx, cy), earth_r, 2)
        pygame.draw.ellipse(surf, (22, 163, 74), pygame.Rect(cx - earth_r * 0.65, cy - earth_r * 0.42, earth_r * 0.75, earth_r * 0.48))
        pygame.draw.ellipse(surf, (22, 163, 74), pygame.Rect(cx, cy + earth_r * 0.05, earth_r * 0.64, earth_r * 0.40))

        # 7. Clean 3-Line Header (No Settings button in normal view)
        time_color = (248, 250, 252) if is_dark else (15, 23, 42)
        date_color = (251, 191, 36) if is_dark else (146, 64, 14)
        loc_color = (203, 213, 225) if is_dark else (51, 65, 85)

        time_str = now_local.strftime("%-I:%M %p")
        hijri_str = gregorian_to_hijri_str(now_local)
        greg_str = f"{now_local.strftime('%B')} {now_local.day}, {now_local.year}"
        arabic_extra = f" · {active_arabic_hour[0]} ({active_arabic_hour[1]})" if (tick_mode == "seasonal_arabic" and active_arabic_hour) else ""

        s_time = self.font_time_big.render(time_str, True, time_color)
        s_dates = self.font_dates.render(f"{hijri_str} | {greg_str}", True, date_color)
        s_loc = self.font_loc.render(f"{loc_name}{arabic_extra}", True, loc_color)

        surf.blit(s_time, s_time.get_rect(center=(cx, 54)))
        surf.blit(s_dates, s_dates.get_rect(center=(cx, 104)))
        surf.blit(s_loc, s_loc.get_rect(center=(cx, 140)))

        # 8. Modal Settings Dialog (only visible after double-clicking anywhere)
        if self.settings_open:
            self._draw_settings_modal(surf, is_dark)

    def _draw_settings_modal(self, surf, is_dark):
        self.ui_rects.clear()
        dim = pygame.Surface((self.width, self.height), pygame.SRCALPHA)
        dim.fill((0, 0, 0, 140))
        surf.blit(dim, (0, 0))

        mw, mh = 760, 520
        mx = (self.width - mw) // 2
        my = (self.height - mh) // 2
        modal_rect = pygame.Rect(mx, my, mw, mh)
        self.ui_rects["modal"] = modal_rect

        panel_bg = (17, 24, 39) if is_dark else (235, 231, 222)
        border_col = (75, 85, 99) if is_dark else (148, 163, 184)
        label_col = (147, 197, 253) if is_dark else (51, 65, 85)
        btn_bg = (31, 41, 55) if is_dark else (248, 250, 252)
        btn_fg = (248, 250, 252) if is_dark else (15, 23, 42)

        pygame.draw.rect(surf, panel_bg, modal_rect, border_radius=16)
        pygame.draw.rect(surf, border_col, modal_rect, 2, border_radius=16)

        title_s = self.font_modal_title.render("Clock Settings", True, btn_fg)
        surf.blit(title_s, (mx + 28, my + 22))

        tick_labels = {
            "standard": "Standard 24h",
            "seasonal_plain": "1/12 Day & Night",
            "seasonal_arabic": "1/12 Day & Night (Arabic)",
            "seasonal_time": "1/12 Day & Night (AM/PM)",
        }
        moon_labels = {
            "clock_time": "Clock Time (Above Horizon)",
            "elongation": "Celestial Angle (Elongation)",
        }
        star_labels = {
            "off": "Off",
            "transit": "Meridian Transit Strip (Opt 1)",
            "live": "Live Night Sky (Opt 3)",
        }
        theme_labels = {
            "light": "Light (Muted Stone)",
            "dark": "Dark (Midnight Sky)",
        }

        loc_display = self.coord_buffer if self.typing_coords else self.get_location()["name"]
        rows = [
            ("city", "Location:", loc_display),
            ("theme", "Theme:", theme_labels[self.settings["theme"]]),
            ("tick_mode", "Perimeter Ticks:", tick_labels[self.settings["tick_mode"]]),
            ("moon_mode", "Moon Display:", moon_labels[self.settings["moon_mode"]]),
            ("star_mode", "Night Sky Stars:", star_labels[self.settings["star_mode"]]),
        ]

        row_y = my + 82
        for key, lbl, val in rows:
            ls = self.font_modal_label.render(lbl, True, label_col)
            surf.blit(ls, (mx + 28, row_y + 11))

            box = pygame.Rect(mx + 240, row_y, mw - 272, 48)
            self.ui_rects[key] = box
            pygame.draw.rect(surf, btn_bg, box, border_radius=10)
            pygame.draw.rect(surf, border_col, box, 2, border_radius=10)

            vs = self.font_modal_val.render(val, True, btn_fg)
            surf.blit(vs, (box.x + 16, box.y + 11))
            row_y += 64

        hint_txt = "Click any row to cycle options · Or type 'lat, lon' + Enter for custom coordinates"
        hs = self.font_modal_hint.render(hint_txt, True, label_col)
        surf.blit(hs, (mx + 28, my + mh - 95))

        done_rect = pygame.Rect(mx + mw - 168, my + mh - 64, 136, 44)
        self.ui_rects["done"] = done_rect
        pygame.draw.rect(surf, (22, 163, 74), done_rect, border_radius=10)
        ds = self.font_modal_val.render("Done", True, (255, 255, 255))
        surf.blit(ds, ds.get_rect(center=done_rect.center))

    def handle_click(self, x, y, is_double):
        if is_double:
            self.settings_open = not self.settings_open
            self.typing_coords = False
            if not self.settings_open:
                self._save_settings()
            return True

        if not self.settings_open:
            return False

        pt = (x, y)
        if "done" in self.ui_rects and self.ui_rects["done"].collidepoint(pt):
            self.settings_open = False
            self.typing_coords = False
            self._save_settings()
            return True

        if "city" in self.ui_rects and self.ui_rects["city"].collidepoint(pt):
            self.settings["custom_city"] = None
            self.settings["city_idx"] = (self.settings.get("city_idx", 0) + 1) % len(OFFLINE_CITIES)
            self.typing_coords = False
            self._save_settings()
            return True

        if "theme" in self.ui_rects and self.ui_rects["theme"].collidepoint(pt):
            self.settings["theme"] = "dark" if self.settings["theme"] == "light" else "light"
            self._save_settings()
            return True

        if "tick_mode" in self.ui_rects and self.ui_rects["tick_mode"].collidepoint(pt):
            order = ["standard", "seasonal_plain", "seasonal_arabic", "seasonal_time"]
            nxt = order[(order.index(self.settings["tick_mode"]) + 1) % len(order)]
            self.settings["tick_mode"] = nxt
            self._save_settings()
            return True

        if "moon_mode" in self.ui_rects and self.ui_rects["moon_mode"].collidepoint(pt):
            self.settings["moon_mode"] = "elongation" if self.settings["moon_mode"] == "clock_time" else "clock_time"
            self._save_settings()
            return True

        if "star_mode" in self.ui_rects and self.ui_rects["star_mode"].collidepoint(pt):
            order = ["off", "transit", "live"]
            nxt = order[(order.index(self.settings["star_mode"]) + 1) % len(order)]
            self.settings["star_mode"] = nxt
            self._save_settings()
            return True

        return False

    def handle_keydown(self, event):
        if not self.settings_open:
            return False

        if event.key == pygame.K_ESCAPE:
            self.settings_open = False
            self.typing_coords = False
            self._save_settings()
            return True

        if event.key == pygame.K_RETURN and self.typing_coords:
            parts = [p.strip() for p in self.coord_buffer.split(",")]
            if len(parts) == 2:
                try:
                    lat = float(parts[0])
                    lon = float(parts[1])
                    if -90.0 <= lat <= 90.0 and -180.0 <= lon <= 180.0:
                        # Infer closest timezone from built-in cities
                        best = min(OFFLINE_CITIES, key=lambda c: (c["lat"] - lat) ** 2 + (c["lon"] - lon) ** 2)
                        tz = best["tz"] if ((best["lat"] - lat) ** 2 + (best["lon"] - lon) ** 2) < 16.0 else "UTC"
                        self.settings["custom_city"] = {
                            "name": f"{lat:.4f}°, {lon:.4f}°",
                            "lat": lat,
                            "lon": lon,
                            "tz": tz,
                        }
                        self._save_settings()
                except ValueError:
                    pass
            self.typing_coords = False
            self.coord_buffer = ""
            return True

        if event.key == pygame.K_BACKSPACE and self.typing_coords:
            self.coord_buffer = self.coord_buffer[:-1]
            return True

        if event.unicode and (event.unicode.isdigit() or event.unicode in ".-, "):
            if not self.typing_coords:
                self.typing_coords = True
                self.coord_buffer = ""
            self.coord_buffer += event.unicode
            return True

        return False


if __name__ == "__main__":
    app = PrayerClockApp(1920, 1080)
    runner = FramebufferRunner(1920, 1080)
    runner.run(app)

import os
import json
import math
import datetime
from zoneinfo import ZoneInfo
import pygame

try:
    import arabic_reshaper
    from bidi.algorithm import get_display as bidi_get_display
    HAS_ARABIC_SHAPER = True
except ImportError:
    HAS_ARABIC_SHAPER = False

def shape_arabic(text):
    if HAS_ARABIC_SHAPER:
        return bidi_get_display(arabic_reshaper.reshape(text))
    return text[::-1]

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
    {"name": "Denver, CO", "lat": 39.7392, "lon": -104.9903, "tz": "America/Denver"},
    {"name": "Chicago, IL", "lat": 41.8781, "lon": -87.6298, "tz": "America/Chicago"},
    {"name": "New York, NY", "lat": 40.7128, "lon": -74.0060, "tz": "America/New_York"},
    {"name": "Washington, DC", "lat": 38.9072, "lon": -77.0369, "tz": "America/New_York"},
    {"name": "Toronto, Canada", "lat": 43.6532, "lon": -79.3832, "tz": "America/Toronto"},
    {"name": "London, UK", "lat": 51.5072, "lon": -0.1276, "tz": "Europe/London"},
    {"name": "Paris, France", "lat": 48.8566, "lon": 2.3522, "tz": "Europe/Paris"},
    {"name": "Istanbul, Turkey", "lat": 41.0082, "lon": 28.9784, "tz": "Europe/Istanbul"},
    {"name": "Mecca, Saudi Arabia", "lat": 21.4225, "lon": 39.8262, "tz": "Asia/Riyadh"},
    {"name": "Medina, Saudi Arabia", "lat": 24.4672, "lon": 39.6024, "tz": "Asia/Riyadh"},
    {"name": "Riyadh, Saudi Arabia", "lat": 24.7136, "lon": 46.6753, "tz": "Asia/Riyadh"},
    {"name": "Dubai, UAE", "lat": 25.2048, "lon": 55.2708, "tz": "Asia/Dubai"},
    {"name": "Cairo, Egypt", "lat": 30.0444, "lon": 31.2357, "tz": "Africa/Cairo"},
    {"name": "Amman, Jordan", "lat": 31.9454, "lon": 35.9284, "tz": "Asia/Amman"},
    {"name": "Karachi, Pakistan", "lat": 24.8607, "lon": 67.0011, "tz": "Asia/Karachi"},
    {"name": "New Delhi, India", "lat": 28.6139, "lon": 77.2090, "tz": "Asia/Kolkata"},
    {"name": "Kuala Lumpur, Malaysia", "lat": 3.1390, "lon": 101.6869, "tz": "Asia/Kuala_Lumpur"},
    {"name": "Jakarta, Indonesia", "lat": -6.2088, "lon": 106.8456, "tz": "Asia/Jakarta"},
    {"name": "Tokyo, Japan", "lat": 35.6762, "lon": 139.6503, "tz": "Asia/Tokyo"},
    {"name": "Sydney, Australia", "lat": -33.8688, "lon": 151.2093, "tz": "Australia/Sydney"},
]

COMMON_TIMEZONES = [
    "America/Los_Angeles", "America/Denver", "America/Chicago", "America/New_York",
    "UTC", "Europe/London", "Europe/Paris", "Europe/Istanbul",
    "Africa/Cairo", "Asia/Riyadh", "Asia/Dubai", "Asia/Karachi",
    "Asia/Kolkata", "Asia/Kuala_Lumpur", "Asia/Tokyo", "Australia/Sydney",
]

DAY_HOURS_ARABIC = [
    ("الشُّرُوق", "Al-Shuruq"), ("البُكُور", "Al-Bukur"), ("الغُدْوَة", "Al-Ghudwah"),
    ("الضُّحَى", "Al-Duha"), ("الهَاجِرَة", "Al-Hajirah"), ("الظَّهِيرَة", "Al-Dhahirah"),
    ("الرَّوَاح", "Al-Rawah"), ("العَصْر", "Al-'Asr"), ("القَصْر", "Al-Qasr"),
    ("الأَصِيل", "Al-Asil"), ("العَشِيّ", "Al-'Ashiyy"), ("الغُرُوب", "Al-Ghurub"),
]

NIGHT_HOURS_ARABIC = [
    ("الشَّفَق", "Al-Shafaq"), ("الغَسَق", "Al-Ghassaq"), ("العَتَمَة", "Al-'Atamah"),
    ("السُّدْفَة", "Al-Sudfah"), ("الفَحْمَة", "Al-Fahmah"), ("الزُّلَّة", "Al-Zullah"),
    ("الزُّلْفَة", "Al-Zulfah"), ("البُهْرَة", "Al-Buhrah"), ("السَّحَر", "Al-Sahar"),
    ("الفَجْر", "Al-Fajr"), ("الصُّبْح", "Al-Subh"), ("الصَّبَاح", "Al-Sabah"),
]

HIJRI_MONTHS = [
    "Muharram", "Safar", "Rabi' al-Awwal", "Rabi' al-Thani",
    "Jumada al-Ula", "Jumada al-Akhirah", "Rajab", "Sha'ban",
    "Ramadan", "Shawwal", "Dhu al-Qa'dah", "Dhu al-Hijjah",
]

def gregorian_to_hijri_str(dt_local):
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
    return {"solarNoon": from_julian(Jnoon), "sunrise": sunrise, "sunset": sunset, "fajr": fajr, "isha": isha}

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
        pygame.font.init()
        self.screen_w = width
        self.screen_h = height

        self.settings = {
            "city_idx": 0,
            "custom_city": None,
            "theme": "light",          # "light" | "dark"
            "rotation": 0,             # 0 | 90 | 180 | 270
            "offset_x": 0,
            "offset_y": 0,
            "zoom": 1.0,               # 0.55 .. 1.35
            "header_gap": 42,          # px between bottom of header and top of Dhuhr label
            "tick_mode": "standard",   # "standard" | "seasonal_plain" | "seasonal_arabic" | "seasonal_time"
            "moon_mode": "clock_time", # "clock_time" | "elongation"
            "star_mode": "transit",    # "off" | "transit" | "live"
        }
        self._load_settings()
        self.draft = dict(self.settings)

        self._base_clock_surf = None
        self._base_dims = None
        self._clock_dirty = True

        self.settings_open = False
        self.modal_view = "main"
        self.city_page = 0
        self.ui_rects = {}

        self.kp_field = "lat"
        self.kp_lat = "32.9483"
        self.kp_lon = "-96.7299"
        self.kp_tz_idx = 2

        self.font_time_big = pygame.font.SysFont("dejavusans", 56, bold=True)
        self.font_dates = pygame.font.SysFont("dejavusans", 22, bold=True)
        self.font_loc = pygame.font.SysFont("dejavusans", 20, bold=False)

        self.font_dial_time = pygame.font.SysFont("dejavusans", 15, bold=True)
        self.font_dial_arabic = self._load_arabic_font(21)

        self.font_modal_title = pygame.font.SysFont("dejavusans", 27, bold=True)
        self.font_modal_label = pygame.font.SysFont("dejavusans", 19, bold=True)
        self.font_modal_val = pygame.font.SysFont("dejavusans", 18, bold=True)
        self.font_modal_small = pygame.font.SysFont("dejavusans", 16, bold=True)

    def _load_arabic_font(self, size):
        candidates = [
            "/usr/share/fonts/truetype/noto/NotoSansArabic-Bold.ttf",
            "/usr/share/fonts/truetype/noto/NotoNaskhArabic-Bold.ttf",
            "/usr/share/fonts/truetype/noto/NotoSansArabic-Regular.ttf",
            "/usr/share/fonts/truetype/amiri/Amiri-Bold.ttf",
        ]
        for path in candidates:
            if os.path.exists(path):
                try:
                    return pygame.font.Font(path, size)
                except Exception:
                    pass
        for name in ("notosansarabic", "notonaskharabic", "amiri", "dejavusans"):
            f = pygame.font.SysFont(name, size, bold=True)
            if f:
                return f
        return pygame.font.SysFont(None, size)

    def _load_settings(self):
        if os.path.exists(SETTINGS_PATH):
            try:
                with open(SETTINGS_PATH, "r", encoding="utf-8") as f:
                    self.settings.update(json.load(f))
            except Exception:
                pass

    def _save_settings(self):
        try:
            with open(SETTINGS_PATH, "w", encoding="utf-8") as f:
                json.dump(self.settings, f, indent=2)
        except Exception:
            pass

    def _active_cfg(self):
        return self.draft if self.settings_open else self.settings

    def get_logical_size(self, cfg=None):
        c = cfg or self._active_cfg()
        rot = int(c.get("rotation", 0)) % 360
        if rot in (90, 270):
            return self.screen_h, self.screen_w
        return self.screen_w, self.screen_h

    def screen_to_logical(self, sx, sy):
        rot = int(self._active_cfg().get("rotation", 0)) % 360
        if rot == 0:
            return sx, sy
        elif rot == 90:
            return self.screen_h - 1 - sy, sx
        elif rot == 180:
            return self.screen_w - 1 - sx, self.screen_h - 1 - sy
        elif rot == 270:
            return sy, self.screen_w - 1 - sx
        return sx, sy

    def get_location(self, cfg=None):
        c = cfg or self._active_cfg()
        if c.get("custom_city"):
            return c["custom_city"]
        idx = c.get("city_idx", 0) % len(OFFLINE_CITIES)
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

    def _compute_layout(self, lw, lh, cfg):
        zoom = max(0.50, min(1.40, float(cfg.get("zoom", 1.0))))
        header_gap = max(10, min(260, int(cfg.get("header_gap", 42))))
        ox = int(cfg.get("offset_x", 0))
        oy = int(cfg.get("offset_y", 0))

        base_r = 345.0 if lw >= lh else 330.0
        r = base_r * zoom

        scale = r / 345.0
        label_pad_x = 70.0 * scale + 72.0 * max(0.72, scale)
        label_pad_y = 52.0 * scale + 34.0 * max(0.72, scale)

        max_r_horiz = (lw / 2.0 - 5.0 - abs(ox)) / (1.0 + (70.0 / 345.0) + (72.0 / 345.0))
        if r > max_r_horiz:
            r = max(140.0, max_r_horiz)
            scale = r / 345.0
            label_pad_x = 70.0 * scale + 72.0 * max(0.72, scale)
            label_pad_y = 52.0 * scale + 34.0 * max(0.72, scale)

        header_block_h = 108
        total_h = header_block_h + header_gap + (r + label_pad_y) * 2.0
        top_y = max(10.0, (lh - total_h) / 2.0) + oy

        if top_y < 5.0:
            top_y = 5.0
        bottom_y = top_y + total_h
        if bottom_y > lh - 5.0:
            overflow = bottom_y - (lh - 5.0)
            top_y = max(5.0, top_y - overflow)
            avail_for_dial = (lh - 10.0) - header_block_h - header_gap
            if avail_for_dial > 260.0:
                r = min(r, (avail_for_dial / 2.0) / (1.0 + 52.0 / 345.0 + 34.0 / 345.0))
                scale = r / 345.0
                label_pad_x = 70.0 * scale + 72.0 * max(0.72, scale)
                label_pad_y = 52.0 * scale + 34.0 * max(0.72, scale)

        cx = int(lw // 2 + ox)
        min_cx = int(5 + r + label_pad_x)
        max_cx = int(lw - 5 - r - label_pad_x)
        if min_cx <= max_cx:
            cx = max(min_cx, min(max_cx, cx))

        hdr_time_y = int(top_y + 26)
        cy = int(top_y + header_block_h + header_gap + r + label_pad_y)

        p_name_sz = max(18, int(round(30 * max(0.70, scale))))
        p_time_sz = max(15, int(round(24 * max(0.70, scale))))
        font_p_name = pygame.font.SysFont("dejavusans", p_name_sz, bold=True)
        font_p_time = pygame.font.SysFont("dejavusans", p_time_sz, bold=True)

        return {
            "cx": cx,
            "cy": cy,
            "r": r,
            "scale": scale,
            "hdr_time_y": hdr_time_y,
            "header_rect": pygame.Rect(cx - 290, int(top_y), 580, header_block_h),
            "font_p_name": font_p_name,
            "font_p_time": font_p_time,
        }

    def _prayer_label_rect(self, layout, angle, title, time_str):
        cx, cy, r, scale = layout["cx"], layout["cy"], layout["r"], layout["scale"]
        vertical_factor = abs(math.sin(angle))
        label_r = r + (70.0 - 20.0 * vertical_factor) * scale
        lx = cx + label_r * math.cos(angle)
        ly = cy + label_r * math.sin(angle)

        w1, h1 = layout["font_p_name"].size(title)
        w2, h2 = layout["font_p_time"].size(time_str)
        box_w = max(w1, w2) + 8
        box_h = h1 + h2 + 4
        return pygame.Rect(int(lx - box_w // 2), int(ly - box_h // 2), box_w, box_h), lx, ly

    def _draw_aa_pie(self, surf, cx, cy, r, a_start, a_end, color, alpha=230):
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
        layer = pygame.Surface(surf.get_size(), pygame.SRCALPHA)
        pygame.draw.polygon(layer, (*color, alpha), pts)
        surf.blit(layer, (0, 0))

    def _draw_tick_mark(self, surf, cx, cy, r, angle, is_major, stroke_color):
        inner_r = r * (0.942 if is_major else 0.964)
        lw = 4 if is_major else 2
        x1, y1 = cx + inner_r * math.cos(angle), cy + inner_r * math.sin(angle)
        x2, y2 = cx + r * math.cos(angle), cy + r * math.sin(angle)
        pygame.draw.line(surf, (15, 23, 42), (x1, y1), (x2, y2), lw + 2)
        pygame.draw.line(surf, stroke_color, (x1, y1), (x2, y2), lw)

    def _draw_radial_label(self, surf, cx, cy, r, angle, text, is_daylight, font_obj, is_arabic=False):
        label_r = r * 0.855
        lx = cx + label_r * math.cos(angle)
        ly = cy + label_r * math.sin(angle)

        deg = -math.degrees(angle)
        if math.cos(angle) < 0:
            deg += 180.0

        shaped = shape_arabic(text) if is_arabic else text
        fg = (15, 23, 42) if is_daylight else (248, 250, 252)
        bg = (255, 255, 255) if is_daylight else (11, 15, 25)

        txt_bg = font_obj.render(shaped, True, bg)
        txt_fg = font_obj.render(shaped, True, fg)
        rot_bg = pygame.transform.rotozoom(txt_bg, deg, 1.0)
        rot_fg = pygame.transform.rotozoom(txt_fg, deg, 1.0)

        surf.blit(rot_bg, rot_bg.get_rect(center=(int(lx + 1), int(ly + 1))))
        surf.blit(rot_fg, rot_fg.get_rect(center=(int(lx), int(ly))))

    def _draw_night_starscape(self, surf, cx, cy, r, star_mode, now_utc, times, lat, lon, tz, has_inner_labels):
        if star_mode == "off":
            return

        w, h = surf.get_size()
        max_star_r = r * (0.77 if has_inner_labels else 0.92)
        min_star_r = r * 0.16
        isha_ang = self.dt_to_angle(times["isha"], tz)
        fajr_ang = self.dt_to_angle(times["fajr"], tz)

        star_layer = pygame.Surface((w, h), pygame.SRCALPHA)
        mask_layer = pygame.Surface((w, h), pygame.SRCALPHA)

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

        for id_a, id_b in CONSTELLATION_LINES:
            if id_a not in projected or id_b not in projected:
                continue
            ax, ay, _, _ = projected[id_a]
            bx, by, _, _ = projected[id_b]
            if math.hypot(ax - bx, ay - by) > r * 0.65:
                continue
            pygame.draw.line(star_layer, (148, 163, 184, 65), (int(ax), int(ay)), (int(bx), int(by)), 1)

        for sx, sy, mag, color in projected.values():
            rad_star = max(1.5, 4.4 - mag * 0.72)
            if mag < 1.2:
                pygame.draw.circle(star_layer, (226, 232, 240, 42), (int(sx), int(sy)), int(rad_star * 2.3))
            pygame.draw.circle(star_layer, (*color, 245), (int(sx), int(sy)), max(1, int(round(rad_star))))

        star_layer.blit(mask_layer, (0, 0), special_flags=pygame.BLEND_RGBA_MULT)
        surf.blit(star_layer, (0, 0))

    def _draw_realistic_moon(self, surf, x, y, radius, fraction, phase, is_daytime, sun_angle, alpha_mult=1.0):
        size = int(radius * 2.6)
        mid = size // 2
        moon_surf = pygame.Surface((size, size), pygame.SRCALPHA)

        base_rgba = (30, 41, 59, 36) if is_daytime else (22, 32, 51, 245)
        pygame.draw.circle(moon_surf, base_rgba, (mid, mid), int(radius))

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

        rim_color = (51, 65, 85, 255) if is_daytime else (203, 213, 225, 255)
        pygame.draw.circle(moon_surf, rim_color, (mid, mid), int(radius), 2)

        rot_deg = -math.degrees(sun_angle + math.pi)
        rotated = pygame.transform.rotozoom(moon_surf, rot_deg, 1.0)
        if alpha_mult < 1.0:
            rotated.set_alpha(int(255 * alpha_mult))
        surf.blit(rotated, rotated.get_rect(center=(int(x), int(y))))

    def _draw_prayer_label(self, surf, layout, angle, title, time_str, is_dark):
        lw, lh = surf.get_size()
        rect, lx, ly = self._prayer_label_rect(layout, angle, title, time_str)

        if rect.left < 5:
            lx += (5 - rect.left)
        if rect.right > lw - 5:
            lx -= (rect.right - (lw - 5))
        if rect.top < 5:
            ly += (5 - rect.top)
        if rect.bottom > lh - 5:
            ly -= (rect.bottom - (lh - 5))

        title_color = (255, 255, 255) if is_dark else (15, 23, 42)
        time_color = (226, 232, 240) if is_dark else (51, 65, 85)

        t_surf = layout["font_p_name"].render(title, True, title_color)
        m_surf = layout["font_p_time"].render(time_str, True, time_color)
        offset_y = int(16 * max(0.72, layout["scale"]))

        surf.blit(t_surf, t_surf.get_rect(center=(int(lx), int(ly - offset_y))))
        surf.blit(m_surf, m_surf.get_rect(center=(int(lx), int(ly + offset_y))))
    def _render_barebones_preview(self, surf):
        lw, lh = surf.get_size()
        is_dark = self.draft["theme"] == "dark"
        bg_color = (11, 15, 25) if is_dark else (214, 209, 196)
        fg_color = (248, 250, 252) if is_dark else (15, 23, 42)
        surf.fill(bg_color)

        safe_rect = pygame.Rect(5, 5, lw - 10, lh - 10)
        pygame.draw.rect(surf, (34, 197, 94), safe_rect, 2)

        layout = self._compute_layout(lw, lh, self.draft)
        cx, cy, r = layout["cx"], layout["cy"], int(layout["r"])

        pygame.draw.rect(surf, (59, 130, 246), layout["header_rect"], 2, border_radius=8)
        hs = self.font_modal_label.render("HEADER (Time / Hijri & Gregorian / Location)", True, (59, 130, 246))
        surf.blit(hs, hs.get_rect(center=layout["header_rect"].center))

        pygame.draw.circle(surf, fg_color, (cx, cy), r, 3)
        pygame.draw.line(surf, (148, 163, 184), (cx - r, cy), (cx + r, cy), 1)
        pygame.draw.line(surf, (148, 163, 184), (cx, cy - r), (cx, cy + r), 1)

        sample_labels = [
            (-math.pi * 0.85, "Fajr", "6:12 AM"),
            (-math.pi * 0.72, "Sunrise", "7:28 AM"),
            (-math.pi * 0.50, "Dhuhr", "12:31 PM"),
            (-math.pi * 0.22, "Asr", "3:18 PM"),
            (-math.pi * 0.04, "Maghrib", "5:34 PM"),
            (math.pi * 0.12, "Isha", "6:50 PM"),
        ]
        for ang, title, t_str in sample_labels:
            box, _, _ = self._prayer_label_rect(layout, ang, title, t_str)
            inside = safe_rect.contains(box)
            col = (22, 163, 74) if inside else (239, 68, 68)
            pygame.draw.rect(surf, col, box, 2, border_radius=6)
            ls = self.font_modal_small.render(f"{title} {t_str}", True, fg_color)
            surf.blit(ls, ls.get_rect(center=box.center))

    def _render_base_clock(self, surf):
        lw, lh = surf.get_size()
        loc = self.get_location(self.settings)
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

        bg_color = (11, 15, 25) if is_dark else (214, 209, 196)
        surf.fill(bg_color)

        layout = self._compute_layout(lw, lh, self.settings)
        cx, cy, r = layout["cx"], layout["cy"], layout["r"]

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

        pygame.draw.circle(surf, (17, 24, 39), (cx, cy), int(r))
        self._draw_night_starscape(surf, cx, cy, r, star_mode, now_utc, times, lat, lon, tz, has_inner_labels)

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
            self._draw_prayer_label(surf, layout, a_s, label, self.format_time(start_dt, tz), is_dark)

        isha_ang = self.dt_to_angle(times["isha"], tz)
        self._draw_prayer_label(surf, layout, isha_ang, "Isha", self.format_time(times["isha"], tz), is_dark)

        rim_color = (229, 231, 235) if is_dark else (71, 85, 105)
        pygame.draw.circle(surf, rim_color, (cx, cy), int(r), 3)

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
                    self._draw_radial_label(surf, cx, cy, r, m_ang, DAY_HOURS_ARABIC[i][0], True, self.font_dial_arabic, True)
                elif tick_mode == "seasonal_time":
                    self._draw_radial_label(surf, cx, cy, r, t_ang, self.format_time(t_dt, tz), True, self.font_dial_time, False)

            for i in range(12):
                t_dt = day_end + night_step * i
                t_ang = self.dt_to_angle(t_dt, tz)
                self._draw_tick_mark(surf, cx, cy, r, t_ang, i % 3 == 0, (147, 197, 253))
                if tick_mode == "seasonal_arabic":
                    m_ang = self.dt_to_angle(day_end + night_step * (i + 0.5), tz)
                    self._draw_radial_label(surf, cx, cy, r, m_ang, NIGHT_HOURS_ARABIC[i][0], False, self.font_dial_arabic, True)
                elif tick_mode == "seasonal_time":
                    self._draw_radial_label(surf, cx, cy, r, t_ang, self.format_time(t_dt, tz), False, self.font_dial_time, False)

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

        earth_r = int(r * 0.042)
        pygame.draw.circle(surf, (37, 99, 235), (cx, cy), earth_r)
        pygame.draw.circle(surf, (191, 219, 254), (cx, cy), earth_r, 2)
        pygame.draw.ellipse(surf, (22, 163, 74), pygame.Rect(cx - earth_r * 0.65, cy - earth_r * 0.42, earth_r * 0.75, earth_r * 0.48))
        pygame.draw.ellipse(surf, (22, 163, 74), pygame.Rect(cx, cy + earth_r * 0.05, earth_r * 0.64, earth_r * 0.40))

        time_color = (248, 250, 252) if is_dark else (15, 23, 42)
        date_color = (251, 191, 36) if is_dark else (146, 64, 14)
        loc_color = (203, 213, 225) if is_dark else (51, 65, 85)

        time_str = now_local.strftime("%-I:%M %p")
        hijri_str = gregorian_to_hijri_str(now_local)
        greg_str = f"{now_local.strftime('%B')} {now_local.day}, {now_local.year}"
        if tick_mode == "seasonal_arabic" and active_arabic_hour:
            shaped_hr = shape_arabic(active_arabic_hour[0])
            arabic_extra = f" · {shaped_hr} ({active_arabic_hour[1]})"
        else:
            arabic_extra = ""

        hdr_top = layout["hdr_time_y"]
        s_time = self.font_time_big.render(time_str, True, time_color)
        s_dates = self.font_dates.render(f"{hijri_str} | {greg_str}", True, date_color)
        s_loc = self.font_loc.render(f"{loc_name}{arabic_extra}", True, loc_color)

        surf.blit(s_time, s_time.get_rect(center=(cx, hdr_top)))
        surf.blit(s_dates, s_dates.get_rect(center=(cx, hdr_top + 46)))
        surf.blit(s_loc, s_loc.get_rect(center=(cx, hdr_top + 80)))

    def draw(self, screen_surf, is_periodic_tick=False):
        cfg = self._active_cfg()
        lw, lh = self.get_logical_size(cfg)

        if self.settings_open and self.modal_view == "layout":
            work = pygame.Surface((lw, lh), depth=32)
            self._render_barebones_preview(work)
            self._draw_settings_modal(work)
        else:
            if self._base_clock_surf is None or self._base_dims != (lw, lh):
                self._base_clock_surf = pygame.Surface((lw, lh), depth=32)
                self._base_dims = (lw, lh)
                self._clock_dirty = True

            if self._clock_dirty or is_periodic_tick:
                self._render_base_clock(self._base_clock_surf)
                self._clock_dirty = False

            work = self._base_clock_surf.copy()
            if self.settings_open:
                self._draw_settings_modal(work)

        rot = int(cfg.get("rotation", 0)) % 360
        if rot != 0:
            work = pygame.transform.rotate(work, rot)
        screen_surf.blit(work, (0, 0))

    def _draw_btn(self, surf, rect, text, bg, fg, border_col, font_obj=None):
        f = font_obj or self.font_modal_val
        pygame.draw.rect(surf, bg, rect, border_radius=10)
        pygame.draw.rect(surf, border_col, rect, 2, border_radius=10)
        ts = f.render(text, True, fg)
        surf.blit(ts, ts.get_rect(center=rect.center))

    def _draw_settings_modal(self, surf):
        self.ui_rects.clear()
        lw, lh = surf.get_size()
        is_dark = self.draft["theme"] == "dark"

        panel_bg = (17, 24, 39) if is_dark else (235, 231, 222)
        border_col = (75, 85, 99) if is_dark else (148, 163, 184)
        label_col = (147, 197, 253) if is_dark else (51, 65, 85)
        btn_bg = (31, 41, 55) if is_dark else (248, 250, 252)
        btn_fg = (248, 250, 252) if is_dark else (15, 23, 42)
        accent_bg = (37, 99, 235)

        if self.modal_view == "layout":
            mw = min(840, lw - 30)
            mh = 300
            mx = (lw - mw) // 2
            my = lh - mh - 18

            pygame.draw.rect(surf, panel_bg, pygame.Rect(mx, my, mw, mh), border_radius=14)
            pygame.draw.rect(surf, border_col, pygame.Rect(mx, my, mw, mh), 2, border_radius=14)

            title_s = self.font_modal_title.render("Position, Zoom & Title Gap (Live Wireframe)", True, btn_fg)
            surf.blit(title_s, (mx + 22, my + 14))

            r1_y = my + 58
            z_pct = int(round(self.draft.get("zoom", 1.0) * 100))
            gap_px = int(self.draft.get("header_gap", 42))

            items_r1 = [
                ("zoom_out", "Zoom -", 105),
                ("zoom_in", f"Zoom + ({z_pct}%)", 165),
                ("gap_dec", "Title Gap -", 130),
                ("gap_inc", f"Title Gap + ({gap_px}px)", 190),
                ("layout_reset", "Reset All", 115),
            ]
            bx = mx + 22
            for key, txt, bw in items_r1:
                rb = pygame.Rect(bx, r1_y, bw, 46)
                self.ui_rects[key] = rb
                self._draw_btn(surf, rb, txt, btn_bg, btn_fg, border_col, self.font_modal_small)
                bx += bw + 10

            r2_y = my + 118
            ox = int(self.draft.get("offset_x", 0))
            oy = int(self.draft.get("offset_y", 0))
            lbl = self.font_modal_label.render(f"Offset ({ox:+d}, {oy:+d}):", True, label_col)
            surf.blit(lbl, (mx + 22, r2_y + 11))

            items_r2 = [
                ("nudge_left", "◄ Left", 110),
                ("nudge_right", "Right ►", 115),
                ("nudge_up", "▲ Up", 105),
                ("nudge_down", "Down ▼", 115),
            ]
            bx = mx + 230
            for key, txt, bw in items_r2:
                rb = pygame.Rect(bx, r2_y, bw, 46)
                self.ui_rects[key] = rb
                self._draw_btn(surf, rb, txt, btn_bg, btn_fg, border_col, self.font_modal_small)
                bx += bw + 12

            back_r = pygame.Rect(mx + 22, my + mh - 62, 190, 46)
            save_r = pygame.Rect(mx + mw - 212, my + mh - 62, 190, 46)
            self.ui_rects["back_main"] = back_r
            self.ui_rects["save_apply"] = save_r
            self._draw_btn(surf, back_r, "◄ Back to Settings", btn_bg, btn_fg, border_col, self.font_modal_small)
            self._draw_btn(surf, save_r, "Save & Apply", (22, 163, 74), (255, 255, 255), (21, 128, 61), self.font_modal_small)
            return

        dim = pygame.Surface((lw, lh), pygame.SRCALPHA)
        dim.fill((0, 0, 0, 145))
        surf.blit(dim, (0, 0))

        mw = min(820, lw - 50)
        mh = 640
        mx = (lw - mw) // 2
        my = (lh - mh) // 2

        pygame.draw.rect(surf, panel_bg, pygame.Rect(mx, my, mw, mh), border_radius=16)
        pygame.draw.rect(surf, border_col, pygame.Rect(mx, my, mw, mh), 2, border_radius=16)

        if self.modal_view == "main":
            title_s = self.font_modal_title.render("Clock Settings (Staged)", True, btn_fg)
            surf.blit(title_s, (mx + 28, my + 20))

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

            rows = [
                ("open_city", "Location:", f"{self.get_location(self.draft)['name']}  (Pick)"),
                ("theme", "Theme:", theme_labels[self.draft["theme"]]),
                ("tick_mode", "Perimeter Ticks:", tick_labels[self.draft["tick_mode"]]),
                ("moon_mode", "Moon Display:", moon_labels[self.draft["moon_mode"]]),
                ("star_mode", "Night Sky Stars:", star_labels[self.draft["star_mode"]]),
                ("rotation", "Screen Rotation:", f"{self.draft['rotation']}°"),
                ("open_layout", "Position & Zoom:", "Open Wireframe Calibrator..."),
            ]

            row_y = my + 70
            for key, lbl, val in rows:
                ls = self.font_modal_label.render(lbl, True, label_col)
                surf.blit(ls, (mx + 28, row_y + 10))

                box = pygame.Rect(mx + 235, row_y, mw - 263, 44)
                self.ui_rects[key] = box
                is_sub = key == "open_layout"
                self._draw_btn(
                    surf, box, val,
                    accent_bg if is_sub else btn_bg,
                    (255, 255, 255) if is_sub else btn_fg,
                    border_col, self.font_modal_val,
                )
                row_y += 54

            cancel_r = pygame.Rect(mx + 28, my + mh - 64, 150, 46)
            save_r = pygame.Rect(mx + mw - 218, my + mh - 64, 190, 46)
            self.ui_rects["cancel_close"] = cancel_r
            self.ui_rects["save_apply"] = save_r
            self._draw_btn(surf, cancel_r, "Cancel", btn_bg, btn_fg, border_col)
            self._draw_btn(surf, save_r, "Save & Apply", (22, 163, 74), (255, 255, 255), (21, 128, 61))

        elif self.modal_view == "city_grid":
            title_s = self.font_modal_title.render("Select Location (Mouse-Only)", True, btn_fg)
            surf.blit(title_s, (mx + 28, my + 20))

            per_page = 12
            total_pages = max(1, (len(OFFLINE_CITIES) + per_page - 1) // per_page)
            self.city_page %= total_pages
            start_idx = self.city_page * per_page
            page_cities = OFFLINE_CITIES[start_idx : start_idx + per_page]

            col_w = (mw - 72) // 2
            for idx, city in enumerate(page_cities):
                col = idx % 2
                row = idx // 2
                cx_btn = mx + 28 + col * (col_w + 16)
                cy_btn = my + 76 + row * 58
                rect = pygame.Rect(cx_btn, cy_btn, col_w, 48)
                self.ui_rects[f"pick_city_{start_idx + idx}"] = rect
                is_curr = (self.draft.get("custom_city") is None and self.draft.get("city_idx") == start_idx + idx)
                self._draw_btn(
                    surf, rect, city["name"],
                    accent_bg if is_curr else btn_bg,
                    (255, 255, 255) if is_curr else btn_fg,
                    border_col, self.font_modal_small,
                )

            prev_r = pygame.Rect(mx + 28, my + mh - 66, 120, 46)
            next_r = pygame.Rect(mx + 160, my + mh - 66, 120, 46)
            kp_r = pygame.Rect(mx + 300, my + mh - 66, 240, 46)
            back_r = pygame.Rect(mx + mw - 158, my + mh - 66, 130, 46)

            self.ui_rects["city_prev"] = prev_r
            self.ui_rects["city_next"] = next_r
            self.ui_rects["open_keypad"] = kp_r
            self.ui_rects["back_main"] = back_r

            self._draw_btn(surf, prev_r, "◄ Prev", btn_bg, btn_fg, border_col, self.font_modal_small)
            self._draw_btn(surf, next_r, "Next ►", btn_bg, btn_fg, border_col, self.font_modal_small)
            self._draw_btn(surf, kp_r, "Custom Lat / Lon...", accent_bg, (255, 255, 255), border_col, self.font_modal_small)
            self._draw_btn(surf, back_r, "Back", btn_bg, btn_fg, border_col, self.font_modal_small)

        elif self.modal_view == "keypad":
            title_s = self.font_modal_title.render("Custom Coordinates & Timezone", True, btn_fg)
            surf.blit(title_s, (mx + 28, my + 20))

            lat_r = pygame.Rect(mx + 28, my + 74, (mw - 72) // 2, 50)
            lon_r = pygame.Rect(mx + 44 + (mw - 72) // 2, my + 74, (mw - 72) // 2, 50)
            tz_r = pygame.Rect(mx + 28, my + 136, mw - 56, 46)

            self.ui_rects["kp_sel_lat"] = lat_r
            self.ui_rects["kp_sel_lon"] = lon_r
            self.ui_rects["kp_cycle_tz"] = tz_r

            self._draw_btn(
                surf, lat_r, f"Lat: {self.kp_lat}",
                accent_bg if self.kp_field == "lat" else btn_bg,
                (255, 255, 255) if self.kp_field == "lat" else btn_fg,
                border_col, self.font_modal_val,
            )
            self._draw_btn(
                surf, lon_r, f"Lon: {self.kp_lon}",
                accent_bg if self.kp_field == "lon" else btn_bg,
                (255, 255, 255) if self.kp_field == "lon" else btn_fg,
                border_col, self.font_modal_val,
            )
            tz_name = COMMON_TIMEZONES[self.kp_tz_idx % len(COMMON_TIMEZONES)]
            self._draw_btn(surf, tz_r, f"Timezone: {tz_name}  (Click to Cycle)", btn_bg, btn_fg, border_col, self.font_modal_small)

            keys = [
                ["1", "2", "3", "4", "5"],
                ["6", "7", "8", "9", "0"],
                ["-", ".", "⌫", "Clear", "Swap Lat/Lon"],
            ]
            kw = (mw - 56 - 4 * 10) // 5
            for r_i, row_keys in enumerate(keys):
                for c_i, k_txt in enumerate(row_keys):
                    kr = pygame.Rect(mx + 28 + c_i * (kw + 10), my + 202 + r_i * 64, kw, 54)
                    self.ui_rects[f"kp_key_{k_txt}"] = kr
                    self._draw_btn(surf, kr, k_txt, btn_bg, btn_fg, border_col, self.font_modal_small)

            apply_r = pygame.Rect(mx + 28, my + mh - 66, 220, 46)
            cancel_r = pygame.Rect(mx + mw - 178, my + mh - 66, 150, 46)
            self.ui_rects["kp_apply"] = apply_r
            self.ui_rects["back_city"] = cancel_r

            self._draw_btn(surf, apply_r, "Set Coordinates", (22, 163, 74), (255, 255, 255), (21, 128, 61), self.font_modal_small)
            self._draw_btn(surf, cancel_r, "Cancel", btn_bg, btn_fg, border_col, self.font_modal_small)

    def handle_click(self, sx, sy, is_double):
        lx, ly = self.screen_to_logical(sx, sy)

        if is_double:
            if not self.settings_open:
                self.draft = dict(self.settings)
                self.settings_open = True
                self.modal_view = "main"
            else:
                self.draft = dict(self.settings)
                self.settings_open = False
                self.modal_view = "main"
            return True, False

        if not self.settings_open:
            return False, False

        pt = (lx, ly)

        if "cancel_close" in self.ui_rects and self.ui_rects["cancel_close"].collidepoint(pt):
            self.draft = dict(self.settings)
            self.settings_open = False
            self.modal_view = "main"
            return True, False

        if "save_apply" in self.ui_rects and self.ui_rects["save_apply"].collidepoint(pt):
            self.settings = dict(self.draft)
            self.settings_open = False
            self.modal_view = "main"
            self._clock_dirty = True
            self._save_settings()
            return True, True

        if "back_main" in self.ui_rects and self.ui_rects["back_main"].collidepoint(pt):
            self.modal_view = "main"
            return True, False

        if "back_city" in self.ui_rects and self.ui_rects["back_city"].collidepoint(pt):
            self.modal_view = "city_grid"
            return True, False

        if "open_city" in self.ui_rects and self.ui_rects["open_city"].collidepoint(pt):
            self.modal_view = "city_grid"
            return True, False

        if "open_layout" in self.ui_rects and self.ui_rects["open_layout"].collidepoint(pt):
            self.modal_view = "layout"
            return True, False

        if "open_keypad" in self.ui_rects and self.ui_rects["open_keypad"].collidepoint(pt):
            loc = self.get_location(self.draft)
            self.kp_lat = f"{loc['lat']:.4f}"
            self.kp_lon = f"{loc['lon']:.4f}"
            if loc["tz"] in COMMON_TIMEZONES:
                self.kp_tz_idx = COMMON_TIMEZONES.index(loc["tz"])
            self.modal_view = "keypad"
            return True, False

        if "city_prev" in self.ui_rects and self.ui_rects["city_prev"].collidepoint(pt):
            self.city_page -= 1
            return True, False

        if "city_next" in self.ui_rects and self.ui_rects["city_next"].collidepoint(pt):
            self.city_page += 1
            return True, False

        for key, rect in list(self.ui_rects.items()):
            if key.startswith("pick_city_") and rect.collidepoint(pt):
                self.draft["custom_city"] = None
                self.draft["city_idx"] = int(key.split("_")[-1])
                self.modal_view = "main"
                return True, False

        if "kp_sel_lat" in self.ui_rects and self.ui_rects["kp_sel_lat"].collidepoint(pt):
            self.kp_field = "lat"
            return True, False
        if "kp_sel_lon" in self.ui_rects and self.ui_rects["kp_sel_lon"].collidepoint(pt):
            self.kp_field = "lon"
            return True, False
        if "kp_cycle_tz" in self.ui_rects and self.ui_rects["kp_cycle_tz"].collidepoint(pt):
            self.kp_tz_idx = (self.kp_tz_idx + 1) % len(COMMON_TIMEZONES)
            return True, False

        for key, rect in list(self.ui_rects.items()):
            if key.startswith("kp_key_") and rect.collidepoint(pt):
                token = key[len("kp_key_"):]
                cur = self.kp_lat if self.kp_field == "lat" else self.kp_lon
                if token == "⌫":
                    cur = cur[:-1]
                elif token == "Clear":
                    cur = ""
                elif token == "Swap Lat/Lon":
                    self.kp_field = "lon" if self.kp_field == "lat" else "lat"
                    return True, False
                elif token == "-":
                    cur = cur[1:] if cur.startswith("-") else "-" + cur
                elif token == ".":
                    if "." not in cur:
                        cur += "."
                else:
                    if len(cur) < 10:
                        cur += token
                if self.kp_field == "lat":
                    self.kp_lat = cur
                else:
                    self.kp_lon = cur
                return True, False

        if "kp_apply" in self.ui_rects and self.ui_rects["kp_apply"].collidepoint(pt):
            try:
                lat = float(self.kp_lat)
                lon = float(self.kp_lon)
                if -90.0 <= lat <= 90.0 and -180.0 <= lon <= 180.0:
                    tz = COMMON_TIMEZONES[self.kp_tz_idx % len(COMMON_TIMEZONES)]
                    self.draft["custom_city"] = {
                        "name": f"{lat:.4f}°, {lon:.4f}°",
                        "lat": lat,
                        "lon": lon,
                        "tz": tz,
                    }
                    self.modal_view = "main"
                    return True, False
            except ValueError:
                pass
            return True, False

        if "theme" in self.ui_rects and self.ui_rects["theme"].collidepoint(pt):
            self.draft["theme"] = "dark" if self.draft["theme"] == "light" else "light"
            return True, False

        if "tick_mode" in self.ui_rects and self.ui_rects["tick_mode"].collidepoint(pt):
            order = ["standard", "seasonal_plain", "seasonal_arabic", "seasonal_time"]
            self.draft["tick_mode"] = order[(order.index(self.draft["tick_mode"]) + 1) % len(order)]
            return True, False

        if "moon_mode" in self.ui_rects and self.ui_rects["moon_mode"].collidepoint(pt):
            self.draft["moon_mode"] = "elongation" if self.draft["moon_mode"] == "clock_time" else "clock_time"
            return True, False

        if "star_mode" in self.ui_rects and self.ui_rects["star_mode"].collidepoint(pt):
            order = ["off", "transit", "live"]
            self.draft["star_mode"] = order[(order.index(self.draft["star_mode"]) + 1) % len(order)]
            return True, False

        if "rotation" in self.ui_rects and self.ui_rects["rotation"].collidepoint(pt):
            order = [0, 90, 180, 270]
            cur_r = int(self.draft.get("rotation", 0)) % 360
            self.draft["rotation"] = order[(order.index(cur_r) + 1) % len(order)]
            return True, False

        if "zoom_in" in self.ui_rects and self.ui_rects["zoom_in"].collidepoint(pt):
            self.draft["zoom"] = min(1.35, round(self.draft.get("zoom", 1.0) + 0.05, 2))
            return True, False
        if "zoom_out" in self.ui_rects and self.ui_rects["zoom_out"].collidepoint(pt):
            self.draft["zoom"] = max(0.55, round(self.draft.get("zoom", 1.0) - 0.05, 2))
            return True, False
        if "gap_inc" in self.ui_rects and self.ui_rects["gap_inc"].collidepoint(pt):
            self.draft["header_gap"] = min(240, int(self.draft.get("header_gap", 42)) + 10)
            return True, False
        if "gap_dec" in self.ui_rects and self.ui_rects["gap_dec"].collidepoint(pt):
            self.draft["header_gap"] = max(10, int(self.draft.get("header_gap", 42)) - 10)
            return True, False
        if "layout_reset" in self.ui_rects and self.ui_rects["layout_reset"].collidepoint(pt):
            self.draft["zoom"] = 1.0
            self.draft["header_gap"] = 42
            self.draft["offset_x"] = 0
            self.draft["offset_y"] = 0
            return True, False

        step = 14
        if "nudge_left" in self.ui_rects and self.ui_rects["nudge_left"].collidepoint(pt):
            self.draft["offset_x"] = self.draft.get("offset_x", 0) - step
            return True, False
        if "nudge_right" in self.ui_rects and self.ui_rects["nudge_right"].collidepoint(pt):
            self.draft["offset_x"] = self.draft.get("offset_x", 0) + step
            return True, False
        if "nudge_up" in self.ui_rects and self.ui_rects["nudge_up"].collidepoint(pt):
            self.draft["offset_y"] = self.draft.get("offset_y", 0) - step
            return True, False
        if "nudge_down" in self.ui_rects and self.ui_rects["nudge_down"].collidepoint(pt):
            self.draft["offset_y"] = self.draft.get("offset_y", 0) + step
            return True, False

        return False, False

    def handle_keydown(self, event):
        if self.settings_open and event.key == pygame.K_ESCAPE:
            self.draft = dict(self.settings)
            self.settings_open = False
            self.modal_view = "main"
            return True, False
        return False, False

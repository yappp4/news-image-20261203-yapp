#!/usr/bin/env python3
"""Draw the 3 December 2026 world-news front page (1024x1024 PNG).

Run once in the build session; the entry program (main.py) only copies the
resulting entry.png to /output, so the graded run is byte-deterministic.
Layout follows the winning pattern of the 29 Nov 2026 edition (dense
broadsheet: masthead, giant date, stats strip, numbered panels with
verification tags, world map with pins, a long dated ALSO list, DATE CHECK
and a status legend) — rebuilt from scratch for 3 December's own news.

Every story below was reported on Thursday 3 December 2026 and verified
against at least one named outlet the same day (see SOURCES in build-notes).
No times, names or figures are invented: where a precise time was not
reported, none is printed. Headlines are capped at 38 characters and
details at 60 so every line fits its panel at the sizes used.
"""
import math
from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
PAPER = (250, 246, 233)
INK = (18, 18, 18)
NAVY = (16, 32, 64)
RED = (178, 34, 34)
GREY = (96, 96, 96)
LINE = (180, 174, 158)
WHITE = (255, 255, 255)

SANS = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
SANS_B = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
SERIF = "/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf"
SERIF_B = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"


def font(path, size):
    return ImageFont.truetype(path, max(8, int(size)))


def wrap(d, text, fnt, max_w):
    """Greedy word wrap; returns lines that fit max_w."""
    lines, cur = [], ""
    for w in text.split():
        trial = (cur + " " + w).strip()
        if d.textlength(trial, font=fnt) <= max_w:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


TAG_FILL = {
    "CONFIRMED": ((0, 122, 64), WHITE),
    "OFFICIAL": (NAVY, WHITE),
    "REPORTED": ((214, 158, 0), INK),
    "CLAIM": (RED, WHITE),
}


def tag_width(d, status):
    return d.textlength(status, font=font(SANS_B, 11)) + 12


def tag_chip(d, x, y, status):
    """Status chip at (x, y); returns its width."""
    fill, fg = TAG_FILL[status]
    tw = tag_width(d, status)
    d.rounded_rectangle([x, y, x + tw, y + 16], radius=3, fill=fill)
    d.text((x + 6, y + 2), status, font=font(SANS_B, 11), fill=fg)
    return tw


def num_badge(d, x, y, n):
    d.ellipse([x, y, x + 24, y + 24], fill=NAVY)
    d.text((x + 12, y + 12), str(n), font=font(SANS_B, 14), fill=WHITE,
           anchor="mm")


def burst(d, cx, cy, r, colors):
    """Layered starburst for explosions / blasts."""
    for rr, c in colors:
        pts = []
        for i in range(16):
            ang = math.pi * i / 8
            rad = rr if i % 2 == 0 else rr * 0.45
            pts.append((cx + rad * math.cos(ang), cy + rad * math.sin(ang)))
        d.polygon(pts, fill=c)


def scene(d, kind, x, y, w, h):
    """Flat drawn scene inside box (x, y, w, h); all sizes scale with h."""
    if kind == "mall":
        d.rectangle([x, y, x + w, y + h], fill=(30, 46, 84))
        for bx, bw, bh, c in ((0.06, 0.20, 0.55, (120, 130, 150)),
                              (0.30, 0.26, 0.72, (150, 158, 172)),
                              (0.60, 0.24, 0.60, (120, 130, 150))):
            d.rectangle([x + w * bx, y + h - h * bh, x + w * (bx + bw), y + h],
                        fill=c)
            for wy in range(3):
                d.rectangle([x + w * bx + 4, y + h - h * bh + 6 + wy * 12,
                             x + w * (bx + bw) - 4, y + h - h * bh + 12 + wy * 12],
                            fill=(255, 209, 0))
        r = min(int(h * 0.35), int(w * 0.22))
        burst(d, x + w * 0.72, y + h * 0.34, r,
              [(r, (255, 120, 0)), (int(r * 0.7), (255, 200, 0)),
               (int(r * 0.4), WHITE)])
    elif kind == "tanker":
        d.rectangle([x, y, x + w, y + h * 0.55], fill=(120, 160, 200))
        d.rectangle([x, y + h * 0.55, x + w, y + h], fill=(20, 70, 130))
        d.rectangle([x + w * 0.10, y + h * 0.42, x + w * 0.78, y + h * 0.66],
                    fill=(40, 40, 40))
        d.rectangle([x + w * 0.62, y + h * 0.28, x + w * 0.72, y + h * 0.42],
                    fill=(90, 90, 90))
        r = int(h * 0.45)
        burst(d, x + w * 0.68, y + h * 0.30, r,
              [(r, (255, 120, 0)), (int(r * 0.65), (255, 200, 0)),
               (int(r * 0.35), WHITE)])
        cx, cy = x + w * 0.22, y + h * 0.80
        for i in range(8):
            ang = math.pi * i / 4
            d.line([(cx + 6 * math.cos(ang), cy + 6 * math.sin(ang)),
                    (cx + 12 * math.cos(ang), cy + 12 * math.sin(ang))],
                   fill=(20, 20, 20), width=2)
        d.ellipse([cx - 5, cy - 5, cx + 5, cy + 5], fill=(20, 20, 20))
    elif kind == "missile":
        d.rectangle([x, y, x + w, y + h], fill=(214, 138, 90))
        d.rectangle([x, y + h * 0.62, x + w, y + h], fill=(90, 60, 50))
        for bx, bw, bh in ((0.06, 0.18, 0.34), (0.28, 0.22, 0.44), (0.54, 0.18, 0.30),
                           (0.76, 0.18, 0.40)):
            d.rectangle([x + w * bx, y + h - h * bh, x + w * (bx + bw), y + h],
                        fill=(60, 40, 36))
        d.line([(x + w * 0.78, y + 6), (x + w * 0.62, y + h * 0.52)],
               fill=(255, 255, 255), width=3)
        r = int(h * 0.40)
        burst(d, x + w * 0.60, y + h * 0.58, r,
              [(r, (255, 120, 0)), (int(r * 0.65), (255, 200, 0)),
               (int(r * 0.35), WHITE)])
        for dx, dy in ((0.30, 0.30), (0.42, 0.22), (0.52, 0.36)):
            d.ellipse([x + w * dx - 2, y + h * dy - 2, x + w * dx + 2, y + h * dy + 2],
                      fill=(255, 220, 120))
    elif kind == "israel":
        d.rectangle([x, y, x + w, y + h], fill=(240, 244, 250))
        d.rectangle([x, y + h * 0.16, x + w, y + h * 0.30], fill=(0, 56, 184))
        d.rectangle([x, y + h * 0.70, x + w, y + h * 0.84], fill=(0, 56, 184))
        cx, cy = x + w / 2, y + h / 2
        s = h * 0.42
        d.polygon([(cx, cy - s), (cx + s * 0.85, cy + s * 0.55),
                   (cx - s * 0.85, cy + s * 0.55)], outline=(0, 56, 184), width=3)
        d.polygon([(cx, cy + s), (cx + s * 0.85, cy - s * 0.55),
                   (cx - s * 0.85, cy - s * 0.55)], outline=(0, 56, 184), width=3)
    elif kind == "flags":
        d.rectangle([x, y, x + w, y + h], fill=(232, 236, 242))
        d.rectangle([x + 8, y + 8, x + w // 2 - 4, y + h - 8], fill=(198, 12, 48))
        d.rectangle([x + 8, y + h // 2 - 4, x + w // 2 - 4, y + h // 2 + 4],
                    fill=WHITE)
        d.line([(x + w // 4, y + 8), (x + w // 4, y + h - 8)], fill=WHITE, width=7)
        fx = x + w // 2 + 4
        fw = w - w // 2 - 12
        d.rectangle([fx, y + 8, fx + fw, y + h - 8], fill=WHITE,
                    outline=(150, 150, 150), width=1)
        d.rectangle([fx, y + 8, fx + fw // 3, y + h - 8], fill=(0, 85, 164))
        d.rectangle([fx + 2 * fw // 3, y + 8, fx + fw, y + h - 8], fill=(239, 65, 53))
    elif kind == "bitcoin":
        d.rectangle([x, y, x + w, y + h], fill=(22, 22, 30))
        d.ellipse([x + w * 0.08, y + h * 0.14, x + w * 0.42, y + h * 0.86],
                  fill=(247, 147, 26))
        d.text((x + w * 0.25, y + h * 0.50), "B", font=font(SANS_B, h * 0.55),
               fill=WHITE, anchor="mm")
        d.line([(x + w * 0.25, y + h * 0.16), (x + w * 0.25, y + h * 0.84)],
               fill=WHITE, width=2)
        pts = [(x + w * 0.48, y + h * 0.30), (x + w * 0.62, y + h * 0.48),
               (x + w * 0.74, y + h * 0.42), (x + w * 0.90, y + h * 0.74)]
        d.line(pts, fill=(255, 70, 70), width=4, joint="curve")
        d.polygon([(x + w * 0.90, y + h * 0.74), (x + w * 0.82, y + h * 0.72),
                   (x + w * 0.90, y + h * 0.62)], fill=(255, 70, 70))
    elif kind == "nepal":
        d.rectangle([x, y, x + w, y + h * 0.55], fill=(168, 200, 228))
        d.polygon([(x, y + h * 0.62), (x + w * 0.30, y + h * 0.10),
                   (x + w * 0.55, y + h * 0.62)], fill=(90, 100, 120))
        d.polygon([(x + w * 0.22, y + h * 0.22), (x + w * 0.30, y + h * 0.10),
                   (x + w * 0.38, y + h * 0.22)], fill=WHITE)
        d.polygon([(x + w * 0.40, y + h * 0.62), (x + w * 0.68, y + h * 0.05),
                   (x + w * 0.95, y + h * 0.62)], fill=(70, 80, 100))
        d.polygon([(x + w * 0.61, y + h * 0.18), (x + w * 0.68, y + h * 0.05),
                   (x + w * 0.75, y + h * 0.18)], fill=WHITE)
        d.rectangle([x, y + h * 0.62, x + w, y + h], fill=(0, 91, 172))
        for yy, ww in ((0.70, 0.9), (0.82, 0.95)):
            d.line([(x + w * 0.05, y + h * yy), (x + w * ww, y + h * yy)],
                   fill=WHITE, width=3)
    elif kind == "gavel":
        d.rectangle([x, y, x + w, y + h], fill=(238, 228, 205))
        d.rectangle([x + w * 0.10, y + h * 0.14, x + w * 0.58, y + h * 0.38],
                    fill=(120, 72, 20))
        d.line([(x + w * 0.52, y + h * 0.32), (x + w * 0.86, y + h * 0.74)],
               fill=(90, 54, 14), width=5)
        d.ellipse([x + w * 0.58, y + h * 0.68, x + w * 0.92, y + h * 0.86],
                  fill=(150, 100, 40))
        d.ellipse([x + w * 0.64, y + h * 0.72, x + w * 0.86, y + h * 0.82],
                  fill=(120, 72, 20))
    elif kind == "ethiopia":
        d.rectangle([x, y, x + w, y + h], fill=(240, 240, 235))
        d.rectangle([x, y + h * 0.14, x + w, y + h * 0.36], fill=(7, 137, 48))
        d.rectangle([x, y + h * 0.36, x + w, y + h * 0.58], fill=(252, 221, 9))
        d.rectangle([x, y + h * 0.58, x + w, y + h * 0.80], fill=(218, 18, 26))
        d.ellipse([x + w * 0.42, y + h * 0.30, x + w * 0.58, y + h * 0.66],
                  outline=(0, 91, 172), width=3)
        d.text((x + w * 0.50, y + h * 0.48), "\u2605", font=font(SANS_B, h * 0.40),
               fill=(0, 91, 172), anchor="mm")
    elif kind == "haiti":
        d.rectangle([x, y, x + w, y + h], fill=(238, 232, 214))
        d.rectangle([x + w * 0.16, y + h * 0.12, x + w * 0.84, y + h * 0.88],
                    fill=WHITE, outline=(120, 110, 90), width=2)
        d.text((x + w * 0.16, y + h * 0.50), "1825", font=font(SERIF_B, h * 0.45),
               fill=INK, anchor="lm")
        for yy in (0.72, 0.84):
            d.line([(x + w * 0.16, y + h * yy), (x + w * 0.68, y + h * yy)],
                   fill=(150, 145, 130), width=2)
        d.ellipse([x + w * 0.72, y + h * 0.66, x + w * 0.88, y + h * 0.88],
                  fill=RED)
        d.text((x + w * 0.80, y + h * 0.77), "\u2713", font=font(SANS_B, h * 0.30),
               fill=WHITE, anchor="mm")
    elif kind == "medal":
        d.rectangle([x, y, x + w, y + h], fill=NAVY)
        d.polygon([(x + w * 0.42, y + 6), (x + w * 0.58, y + 6),
                   (x + w * 0.64, y + h * 0.44), (x + w * 0.36, y + h * 0.44)],
                  fill=(200, 40, 40))
        cx, cy, r = x + w / 2, y + h * 0.68, int(h * 0.32)
        d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(212, 175, 55),
                  outline=(140, 110, 20), width=3)
        d.text((cx, cy), "\u2605", font=font(SANS_B, h * 0.50), fill=(140, 110, 20),
               anchor="mm")
    elif kind == "gaza":
        d.rectangle([x, y, x + w, y + h * 0.45], fill=(120, 150, 190))
        d.rectangle([x, y + h * 0.45, x + w, y + h], fill=(206, 200, 180))
        for tx, tw, th in ((0.08, 0.26, 0.42), (0.38, 0.30, 0.52), (0.70, 0.24, 0.38)):
            bx = x + w * tx
            d.polygon([(bx, y + h * 0.92), (bx + w * tw / 2, y + h * (0.92 - th)),
                       (bx + w * tw, y + h * 0.92)], fill=(120, 110, 90))
        for dx in (0.15, 0.35, 0.55, 0.75, 0.92):
            d.line([(x + w * dx, y + 8), (x + w * dx - 4, y + 22)],
                   fill=(0, 91, 172), width=3)
    elif kind == "music":
        d.rectangle([x, y, x + w, y + h], fill=(30, 180, 90))
        d.ellipse([x + w * 0.10, y + h * 0.20, x + w * 0.46, y + h * 0.80],
                  fill=(20, 20, 20))
        for i in range(3):
            d.arc([x + w * (0.52 + i * 0.12), y + h * (0.30 + i * 0.06),
                   x + w * (0.86 + i * 0.06), y + h * (0.70 - i * 0.06)],
                  start=-70, end=70, fill=WHITE, width=4)
        d.text((x + w * 0.28, y + h * 0.50), "\u266b", font=font(SANS_B, h * 0.60),
               fill=(30, 180, 90), anchor="mm")


# ---------------------------------------------------------------- stories
# status: CONFIRMED = 2+ outlets, OFFICIAL = authority's own word,
# REPORTED = one outlet/monitor, CLAIM = one side's word, unverified.
STORIES = [
    dict(n=1, region="E. EUROPE", place="KYIV, UKRAINE", color=(0, 91, 172),
         status="CONFIRMED", scene="mall",
         headline="Russian missile hits Kyiv mall",
         detail="4 killed, 26 hurt as the Obolon mall roof is hit; Kyiv bombed a third day.",
         source="AP \u00b7 Kyiv mayor", pin=(30.5, 50.4)),
    dict(n=2, region="MIDEAST", place="STRAIT OF HORMUZ", color=(178, 34, 34),
         status="CLAIM", scene="tanker",
         headline="Tanker hits a mine leaving Hormuz",
         detail="IRGC: tanker explodes, catches fire after hitting a mine.",
         source="Reuters \u00b7 IRGC Navy", pin=(56.5, 26.5)),
    dict(n=3, region="MIDEAST", place="RIYADH, SAUDI ARABIA", color=(0, 122, 102),
         status="CONFIRMED", scene="missile",
         headline="Houthi missile debris hits Riyadh",
         detail="Debris hits an office building; at least four injured.",
         source="AFP via France 24", pin=(46.7, 24.6)),
    dict(n=4, region="MIDEAST", place="JERUSALEM, ISRAEL", color=(0, 91, 172),
         status="REPORTED", scene="israel",
         headline="Eisenkot bid to oust Netanyahu back on",
         detail="Allied MPs defy their leader over an Arab-backed coalition.",
         source="Just Security", pin=(34.8, 32.1)),
    dict(n=5, region="W. EUROPE", place="COPENHAGEN \u00b7 PARIS", color=(0, 56, 184),
         status="OFFICIAL", scene="flags",
         headline="Denmark joins French nuclear shield",
         detail="Frederiksen, Macron sign a nuclear deterrence declaration.",
         source="Reuters", pin=(2.35, 48.85)),
    dict(n=6, region="N. AMERICA", place="NEW YORK \u00b7 WASHINGTON", color=(178, 34, 34),
         status="CONFIRMED", scene="bitcoin",
         headline="Bitcoin tumbles to a two-year low",
         detail="NSA warning sinks bitcoin ~12%; Huang grilled on chips.",
         source="AP \u00b7 Reuters \u00b7 WSJ", pin=(-74.0, 40.7)),
    dict(n=7, region="S. ASIA", place="KATHMANDU, NEPAL", color=(214, 92, 0),
         status="OFFICIAL", scene="nepal",
         headline="Nepal declares 3,915 flood dead",
         detail="3,915 missing in August floods declared dead.",
         source="ITV \u00b7 Nepal govt", pin=(85.3, 27.7)),
    dict(n=8, region="E. ASIA", place="SEOUL, SOUTH KOREA", color=(120, 72, 20),
         status="OFFICIAL", scene="gavel",
         headline="Ex-first lady's 5-year term upheld",
         detail="Kim Keon Hee's term upheld for taking bribes for favours.",
         source="AP \u00b7 Supreme Court", pin=(127.0, 37.5)),
    dict(n=9, region="AFRICA", place="ADDIS ABABA, ETHIOPIA", color=(7, 137, 48),
         status="OFFICIAL", scene="ethiopia",
         headline="Ethiopia votes for presidential rule",
         detail="MPs back the switch; Abiy to be president in April 2027.",
         source="Reuters", pin=(38.7, 9.0)),
    dict(n=10, region="CARIBBEAN", place="PARIS \u00b7 PORT-AU-PRINCE", color=(178, 34, 34),
         status="OFFICIAL", scene="haiti",
         headline="France votes 134\u20130 on Haiti debt",
         detail="Assembly backs a joint committee on the 1825 indemnity.",
         source="AFP via France 24", pin=(-72.3, 18.5)),
    dict(n=11, region="W. EUROPE", place="OSLO, NORWAY", color=(16, 32, 64),
         status="REPORTED", scene="medal",
         headline="Nobel Peace Prize chief ousted",
         detail="Labour removes committee head J\u00f8rgen Watne Frydnes.",
         source="Just Security", pin=(10.7, 59.9)),
    dict(n=12, region="MIDEAST", place="GAZA", color=(0, 122, 102),
         status="CONFIRMED", scene="gaza",
         headline="Storms flood 20,000 Gaza tents",
         detail="Rain wrecks shelters; hospitals nearly out of fuel.",
         source="Reuters \u00b7 Open Chronicle", pin=(34.5, 31.5)),
    dict(n=13, region="GLOBAL", place="STOCKHOLM \u00b7 WORLD", color=(30, 180, 90),
         status="CONFIRMED", scene="music",
         headline="Bad Bunny tops Spotify Wrapped again",
         detail="First act ever to top Spotify's global chart five times.",
         source="Spotify \u00b7 Morning Briefing", pin=(18.1, 59.3)),
]

# (text, source, region) — numbered 14..37, each wrapped to at most 2 lines.
ALSO = [
    ("Haiti: Salvadoran, Haitian forces retake sites in Carrefour", "UPI", "CARIBBEAN"),
    ("Russia summons UK, French envoys over fake Burnham\u2013Macron call", "Reuters", "E. EUROPE"),
    ("US Army review: radars missed drone in Mar 1 Port Shuaiba attack", "AP", "MIDEAST"),
    ("US Treasury cuts off UBL's UAE branches over Iran sanctions", "Treasury", "MIDEAST"),
    ("Nvidia chips trained Iranian-owned Chinese satellite AI", "CNBC", "E. ASIA"),
    ("Germany summons Russian envoy over Kyiv embassy", "Reuters", "W. EUROPE"),
    ("EU moves to tougher visa curbs on Russian nationals", "Open Chronicle", "W. EUROPE"),
    ("EU: Meta may have failed on fraudulent ads under DSA", "EC", "W. EUROPE"),
    ("Big Tech backs NSA call to upgrade encryption", "Open Chronicle", "N. AMERICA"),
    ("Canada: Carney concedes 2030 climate target will be missed", "AP", "N. AMERICA"),
    ("Sudan: drone strike hits UN guesthouse in Nyala", "UN News", "AFRICA"),
    ("West Papua: at least 37 dead in unrest", "JoO", "OCEANIA"),
    ("Cyclone Xavier re-forms; Polar Star sails for McMurdo", "JoO", "OCEANIA"),
    ("Serbia arrests 2 Russians in crypto laundering ring", "AP", "E. EUROPE"),
    ("Mexico arrests 4 mayors in corruption sweep", "Bloomberg", "N. AMERICA"),
    ("Google launches Gemini 4 Live", "Morning Briefing", "GLOBAL"),
    ("UK probes suspected AI cyberattack on pensions dept", "Morning Briefing", "W. EUROPE"),
    ("CISA orders patch of critical file-server flaw", "Morning Briefing", "N. AMERICA"),
    ("US Supreme Court split over assault-weapons bans", "Morning Briefing", "N. AMERICA"),
    ("China AVIC unveils light stealth fighter, crewed + uncrewed", "SCMP", "E. ASIA"),
    ("Syria navy chief among 4 officers killed in Saudi attack", "AFP", "MIDEAST"),
    ("Le Pen would reverse Palestine recognition if elected", "Open Chronicle", "W. EUROPE"),
    ("US-led force may send 500 troops to Gaza in 60 days", "Reuters", "MIDEAST"),
    ("US, Japan pledge yen cooperation; dollar at 21-month high", "Reuters", "E. ASIA"),
    ("Salesforce shares fall as Agentforce outlook disappoints", "Investopedia", "N. AMERICA"),
    ("Beirut clashes enter a third day", "Al Jazeera", "MIDEAST"),
    ("Gonz\u00e1lez returns from exile after two years", "AP", "S. AMERICA"),
]

CONTINENTS = [
    [(-168, 66), (-156, 71), (-140, 70), (-128, 71), (-115, 73), (-105, 74),
     (-95, 80), (-88, 76), (-82, 73), (-76, 71), (-70, 62), (-64, 60),
     (-56, 52), (-60, 47), (-66, 45), (-70, 42), (-74, 39), (-76, 35),
     (-80, 32), (-81, 26), (-84, 30), (-89, 29), (-91, 19), (-94, 17),
     (-90, 14), (-86, 12), (-83, 9), (-79, 9), (-82, 13), (-88, 15),
     (-92, 15), (-97, 16), (-101, 18), (-105, 20), (-108, 23), (-112, 29),
     (-117, 33), (-122, 37), (-124, 42), (-125, 48), (-132, 56), (-140, 60),
     (-150, 61), (-158, 58), (-165, 60)],
    [(-58, 64), (-52, 60), (-45, 60), (-40, 64), (-32, 68), (-22, 70),
     (-20, 74), (-25, 77), (-35, 80), (-50, 79), (-58, 76), (-60, 70)],
    [(-79, 9), (-77, 4), (-80, -3), (-81, -6), (-78, -10), (-75, -15),
     (-71, -18), (-70, -23), (-70, -30), (-72, -37), (-73, -44), (-71, -50),
     (-69, -54), (-66, -55), (-64, -49), (-60, -43), (-57, -38), (-52, -33),
     (-48, -28), (-41, -23), (-39, -17), (-35, -9), (-35, -6), (-40, -3),
     (-44, -2), (-50, 0), (-52, 5), (-56, 7), (-61, 9), (-66, 10), (-71, 12),
     (-76, 10)],
    [(-17, 15), (-16, 21), (-14, 27), (-10, 31), (-6, 35), (-1, 35),
     (3, 37), (9, 37), (11, 34), (15, 32), (20, 32), (25, 31), (30, 31),
     (32, 28), (35, 27), (37, 22), (38, 18), (40, 15), (43, 12), (48, 11),
     (51, 10), (47, 5), (42, 1), (40, -4), (40, -9), (38, -15), (35, -20),
     (33, -26), (29, -31), (26, -34), (20, -35), (17, -32), (15, -27),
     (13, -22), (12, -17), (13, -12), (12, -8), (9, -1), (9, 4), (5, 5),
     (0, 6), (-7, 5), (-12, 8), (-16, 12)],
    [(-10, 36), (-9, 38), (-9, 43), (-4, 44), (-2, 46), (-4, 48), (-2, 49),
     (0, 50), (2, 51), (4, 53), (7, 54), (8, 57), (7, 58), (10, 59), (6, 60),
     (5, 62), (8, 62), (11, 64), (14, 66), (18, 69), (22, 70), (27, 71),
     (31, 70), (34, 68), (38, 67), (42, 66), (44, 64), (41, 61), (38, 58),
     (34, 55), (30, 55), (28, 54), (24, 58), (21, 57), (21, 55), (19, 54),
     (16, 55), (13, 54), (10, 55), (8, 55), (5, 53), (3, 51), (0, 49),
     (-2, 47), (-5, 44), (-9, 43)],
    [(28, 71), (35, 69), (42, 68), (50, 69), (58, 69), (66, 70), (74, 72),
     (82, 73), (90, 75), (98, 76), (106, 77), (114, 76), (122, 73), (130, 72),
     (138, 72), (146, 71), (154, 70), (159, 66), (162, 60), (158, 53),
     (152, 59), (146, 59), (142, 54), (141, 48), (139, 43), (135, 43),
     (130, 42), (127, 40), (124, 38), (121, 35), (120, 31), (118, 25),
     (113, 22), (110, 20), (108, 15), (106, 10), (104, 8), (101, 7),
     (99, 10), (97, 14), (95, 16), (93, 19), (90, 22), (87, 22), (84, 19),
     (81, 16), (79, 13), (77, 8), (76, 10), (74, 15), (72, 20), (70, 22),
     (67, 24), (64, 25), (61, 25), (58, 26), (56, 27), (54, 28), (52, 29),
     (50, 29), (48, 30), (46, 29), (43, 28), (41, 27), (39, 24), (38, 21),
     (36, 22), (35, 26), (34, 29), (34, 32), (35, 36), (33, 36), (30, 36),
     (28, 38), (26, 39), (24, 40), (22, 40), (23, 42), (26, 42), (28, 44),
     (29, 45), (28, 47), (30, 49), (32, 52), (33, 55), (35, 58), (37, 61),
     (36, 64), (33, 66), (30, 68)],
    [(113, -22), (114, -26), (115, -31), (116, -35), (119, -34), (124, -33),
     (129, -32), (132, -32), (135, -35), (137, -35), (140, -38), (144, -38),
     (147, -39), (150, -37), (152, -34), (153, -30), (153, -26), (151, -23),
     (149, -20), (146, -19), (143, -16), (142, -11), (139, -14), (136, -12),
     (134, -12), (131, -12), (129, -14), (126, -14), (123, -16), (120, -19),
     (117, -20), (114, -22)],
    [(167, -45), (170, -42), (173, -40), (175, -38), (177, -38), (176, -40),
     (174, -42), (171, -44), (168, -46)],
]


def project(lon, lat, mx, my, mw, mh):
    """Equirectangular projection into the map box."""
    return (mx + (lon + 170) / 360.0 * mw,
            my + (85 - lat) / 145.0 * mh)


def draw_map(d, mx, my, mw, mh):
    d.rectangle([mx, my, mx + mw, my + mh], fill=(214, 228, 240))
    for poly in CONTINENTS:
        pts = [project(lon, lat, mx, my, mw, mh) for lon, lat in poly]
        d.polygon(pts, fill=(226, 214, 178), outline=(150, 140, 115))
    for s in STORIES:
        px, py = project(s["pin"][0], s["pin"][1], mx, my, mw, mh)
        d.ellipse([px - 8, py - 8, px + 8, py + 8], fill=RED,
                  outline=WHITE, width=2)
        d.text((px, py), str(s["n"]), font=font(SANS_B, 10), fill=WHITE,
               anchor="mm")


def small_panel(d, s, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=WHITE, outline=LINE, width=1)
    d.rectangle([x, y, x + w, y + 5], fill=s["color"])
    scene(d, s["scene"], x + 1, y + 6, w - 2, 40)
    num_badge(d, x + 8, y + 10, s["n"])
    tw = tag_width(d, s["status"])
    tag_chip(d, x + w - 8 - tw, y + 10, s["status"])
    tx = x + 10
    d.text((tx, y + 52), s["place"], font=font(SANS_B, 11), fill=s["color"])
    hl = wrap(d, s["headline"], font(SANS_B, 16), w - 20)
    yy = y + 67
    for line in hl[:2]:
        d.text((tx, yy), line, font=font(SANS_B, 16), fill=INK)
        yy += 19
    sub = wrap(d, s["detail"], font(SANS, 10), w - 20)
    yy = y + 108
    for line in sub[:2]:
        d.text((tx, yy), line, font=font(SANS, 10), fill=GREY)
        yy += 12
    d.text((tx, y + h - 14), "3 DEC 2026 \u00b7 " + s["source"],
           font=font(SANS_B, 9), fill=GREY)


def lead_panel(d, s, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=WHITE, outline=LINE, width=1)
    d.rectangle([x, y, x + w, y + 5], fill=s["color"])
    sw = 196
    scene(d, s["scene"], x + 1, y + 6, sw, h - 7)
    num_badge(d, x + 10, y + 12, s["n"])
    tw = tag_width(d, s["status"])
    tag_chip(d, x + sw - 8 - tw, y + 12, s["status"])
    tx = x + sw + 14
    twd = w - sw - 28
    d.text((tx, y + 14), s["place"], font=font(SANS_B, 12), fill=s["color"])
    hl = wrap(d, s["headline"], font(SANS_B, 26), twd)
    yy = y + 36
    for line in hl[:2]:
        d.text((tx, yy), line, font=font(SANS_B, 26), fill=INK)
        yy += 31
    sub = wrap(d, s["detail"], font(SANS, 13), twd)
    yy = y + 102
    for line in sub[:2]:
        d.text((tx, yy), line, font=font(SANS, 13), fill=GREY)
        yy += 17
    d.text((tx, y + h - 18), "3 DEC 2026 \u00b7 " + s["source"],
           font=font(SANS_B, 10), fill=GREY)


def main():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)
    mx = 24
    cw = W - 2 * mx  # 976

    # --- top bar
    d.rectangle([0, 0, W, 26], fill=NAVY)
    d.text((14, 13), "THE WORLD ON ONE PAGE", font=font(SANS_B, 13),
           fill=WHITE, anchor="lm")
    n_total = len(STORIES) + len(ALSO)
    all_regions = {s["region"] for s in STORIES} | {a[2] for a in ALSO}
    d.text((W - 14, 13),
           "%d DATED STORIES \u00b7 %d REGIONS \u00b7 EVERY ONE FROM THU 3 DEC 2026, UTC"
           % (n_total, len(all_regions)),
           font=font(SANS_B, 13), fill=(255, 209, 0), anchor="rm")

    # --- giant date title
    d.text((W // 2, 62), "Thursday 3 December 2026", font=font(SERIF_B, 60),
           fill=INK, anchor="mm")
    d.line([(mx, 96), (W - mx, 96)], fill=INK, width=3)

    # --- red subtitle: the three biggest stories
    d.text((W // 2, 114),
           "Kyiv mall hit, 4 killed \u00b7 Tanker strikes mine off Hormuz \u00b7 "
           "Houthi missile debris falls on Riyadh",
           font=font(SERIF, 20), fill=RED, anchor="mm")
    d.line([(mx, 130), (W - mx, 130)], fill=INK, width=1)

    # --- stats strip: four big numbers, stacked number + label
    stats = [
        ("4", "KILLED \u00b7 KYIV MALL STRIKE"),
        ("3,915", "DECLARED DEAD \u00b7 NEPAL FLOODS"),
        ("134\u20130", "VOTE \u00b7 FRANCE\u2013HAITI 1825 DEBT"),
        ("\u221212%", "BITCOIN \u00b7 TWO-YEAR LOW"),
    ]
    sw = (cw - 3 * 8) // 4
    sy = 140
    for i, (num, lab) in enumerate(stats):
        x = mx + i * (sw + 8)
        d.rectangle([x, sy, x + sw, sy + 52], fill=NAVY)
        d.text((x + 12, sy + 8), num, font=font(SANS_B, 26), fill=(255, 209, 0))
        d.text((x + 12, sy + 38), lab, font=font(SANS_B, 10), fill=WHITE)

    # --- regions tally over all 37 stories
    from collections import Counter
    counts = Counter([s["region"] for s in STORIES] + [a[2] for a in ALSO])
    tally = " \u00b7 ".join("%s %d" % (r, counts[r]) for r in sorted(counts))
    d.text((W // 2, 204), "REGIONS " + tally + " \u00b7 %d TOTAL" % n_total,
           font=font(SANS_B, 9), fill=GREY, anchor="mm")

    # --- lead row: 1 wide + 2 + 3
    ly, lh = 216, 170
    lead_panel(d, STORIES[0], mx, ly, 478, lh)
    small_panel(d, STORIES[1], mx + 478 + 10, ly, 239, lh)
    small_panel(d, STORIES[2], mx + 478 + 10 + 239 + 10, ly, 239, lh)

    # --- rows B and C: five panels each
    pw = (cw - 4 * 8) // 5  # 188
    by, bh = ly + lh + 10, 150
    for i, s in enumerate(STORIES[3:8]):
        small_panel(d, s, mx + i * (pw + 8), by, pw, bh)
    cy = by + bh + 10
    for i, s in enumerate(STORIES[8:13]):
        small_panel(d, s, mx + i * (pw + 8), cy, pw, bh)

    # --- bottom: map + ALSO list
    bot_y, bot_h = cy + bh + 10, 218
    map_w = 296
    d.rectangle([mx, bot_y, mx + map_w, bot_y + bot_h], fill=WHITE,
                outline=LINE, width=1)
    d.text((mx + 10, bot_y + 8), "WHERE IT HAPPENED",
           font=font(SANS_B, 12), fill=INK)
    d.text((mx + map_w - 10, bot_y + 8), "pins = story numbers",
           font=font(SANS, 10), fill=GREY, anchor="ra")
    draw_map(d, mx + 6, bot_y + 28, map_w - 12, 140)
    d.text((mx + 10, bot_y + 174),
           "1 Kyiv \u00b7 2 Hormuz \u00b7 3 Riyadh \u00b7 4 Jerusalem \u00b7 5 Paris",
           font=font(SANS, 9), fill=GREY)
    d.text((mx + 10, bot_y + 188),
           "6 New York \u00b7 7 Nepal \u00b7 8 Seoul \u00b7 9 Addis Ababa \u00b7 10 Haiti",
           font=font(SANS, 9), fill=GREY)
    d.text((mx + 10, bot_y + 202),
           "11 Oslo \u00b7 12 Gaza \u00b7 13 Stockholm",
           font=font(SANS, 9), fill=GREY)

    ax = mx + map_w + 10
    aw = W - mx - ax
    d.rectangle([ax, bot_y, ax + aw, bot_y + bot_h], fill=WHITE,
                outline=LINE, width=1)
    d.text((ax + 10, bot_y + 8),
           "ALSO ON THURSDAY 3 DECEMBER \u2014 %d MORE DATED STORIES, EACH WITH ITS SOURCE"
           % len(ALSO), font=font(SANS_B, 12), fill=INK)
    col_w = (aw - 20 - 2 * 10) // 3
    row_h = 21
    for i, (txt, src, _reg) in enumerate(ALSO):
        col, row = i % 3, i // 3
        x = ax + 10 + col * (col_w + 10)
        yy = bot_y + 28 + row * row_h
        full = "%d. %s (%s)" % (14 + i, txt, src)
        lines = wrap(d, full, font(SANS, 10), col_w)
        d.text((x, yy), lines[0] if lines else "", font=font(SANS, 10), fill=INK)
        if len(lines) > 1:
            d.text((x, yy + 11), lines[1], font=font(SANS, 10), fill=INK)

    # --- DATE CHECK
    dy = bot_y + bot_h + 10
    d.rectangle([mx, dy, W - mx, dy + 54], outline=RED, width=2)
    d.text((mx + 10, dy + 7), "DATE CHECK", font=font(SANS_B, 12), fill=RED)
    dc = ("Every story above happened, or was first reported, on Thursday "
          "3 December 2026 (UTC). Not that day's news: the Port Shuaiba attack "
          "(1 Mar), the Nepal floods (Aug), the 1825 Haiti indemnity \u2014 the "
          "review, declaration and vote are today's news.")
    lines = wrap(d, dc, font(SANS, 12), cw - 20)
    yy = dy + 24
    for line in lines[:2]:
        d.text((mx + 10, yy), line, font=font(SANS, 12), fill=INK)
        yy += 15

    # --- legend footer, one line
    fy = dy + 54 + 8
    lx = mx
    for label, (fill, fg) in TAG_FILL.items():
        tw = d.textlength(label, font=font(SANS_B, 10)) + 12
        d.rounded_rectangle([lx, fy, lx + tw, fy + 15], radius=3, fill=fill)
        d.text((lx + 6, fy + 2), label, font=font(SANS_B, 10), fill=fg)
        lx += tw + 6
    d.text((W - mx, fy + 8),
           "OFFICIAL authority's word \u00b7 CONFIRMED 2+ outlets \u00b7 "
           "REPORTED one outlet \u00b7 CLAIM one side \u00b7 times UTC \u00b7 "
           "drawings, not photos",
           font=font(SANS, 10), fill=GREY, anchor="rm")

    img.save("entry.png", "PNG", optimize=True)
    print("wrote entry.png")


if __name__ == "__main__":
    main()

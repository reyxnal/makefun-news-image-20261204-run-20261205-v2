import os, struct, zlib

W = H = 1024
NAVY = (16, 32, 64)
RED = (178, 24, 32)
BLACK = (18, 18, 18)
WHITE = (255, 255, 255)
CREAM = (248, 244, 232)
GRAY = (90, 90, 90)
LIGHT = (232, 228, 216)
BLUE = (30, 90, 160)
GREEN = (28, 120, 70)
ORANGE = (210, 110, 30)
PURPLE = (110, 60, 150)
TEAL = (20, 130, 130)

FONT = {
'A':["01110","10001","10001","11111","10001","10001","10001"],
'B':["11110","10001","10001","11110","10001","10001","11110"],
'C':["01110","10001","10000","10000","10000","10001","01110"],
'D':["11100","10010","10001","10001","10001","10010","11100"],
'E':["11111","10000","10000","11110","10000","10000","11111"],
'F':["11111","10000","10000","11110","10000","10000","10000"],
'G':["01110","10001","10000","10111","10001","10001","01111"],
'H':["10001","10001","10001","11111","10001","10001","10001"],
'I':["01110","00100","00100","00100","00100","00100","01110"],
'J':["00111","00010","00010","00010","00010","10010","01100"],
'K':["10001","10010","10100","11000","10100","10010","10001"],
'L':["10000","10000","10000","10000","10000","10000","11111"],
'M':["10001","11011","10101","10101","10001","10001","10001"],
'N':["10001","11001","10101","10011","10001","10001","10001"],
'O':["01110","10001","10001","10001","10001","10001","01110"],
'P':["11110","10001","10001","11110","10000","10000","10000"],
'Q':["01110","10001","10001","10001","10101","10010","01101"],
'R':["11110","10001","10001","11110","10100","10010","10001"],
'S':["01111","10000","10000","01110","00001","00001","11110"],
'T':["11111","00100","00100","00100","00100","00100","00100"],
'U':["10001","10001","10001","10001","10001","10001","01110"],
'V':["10001","10001","10001","10001","10001","01010","00100"],
'W':["10001","10001","10001","10101","10101","10101","01010"],
'X':["10001","01010","00100","00100","00100","01010","10001"],
'Y':["10001","01010","00100","00100","00100","00100","00100"],
'Z':["11111","00001","00010","00100","01000","10000","11111"],
'0':["01110","10001","10011","10101","11001","10001","01110"],
'1':["00100","01100","00100","00100","00100","00100","01110"],
'2':["01110","10001","00001","00110","01000","10000","11111"],
'3':["11110","00001","00001","01110","00001","00001","11110"],
'4':["00010","00110","01010","10010","11111","00010","00010"],
'5':["11111","10000","11110","00001","00001","10001","01110"],
'6':["01110","10000","10000","11110","10001","10001","01110"],
'7':["11111","00001","00010","00100","01000","01000","01000"],
'8':["01110","10001","10001","01110","10001","10001","01110"],
'9':["01110","10001","10001","01111","00001","00001","01110"],
' ':["00000"]*7,
'.':["00000","00000","00000","00000","00000","01100","01100"],
',':["00000","00000","00000","00000","01100","00100","01000"],
':':["00000","01100","01100","00000","01100","01100","00000"],
';':["00000","01100","01100","00000","01100","00100","01000"],
'|':["00100"]*7,
'/':["00001","00010","00010","00100","01000","01000","10000"],
'%':["11001","11010","00010","00100","01000","01011","10011"],
'-':["00000","00000","00000","01110","00000","00000","00000"],
'+':["00000","00100","00100","01110","00100","00100","00000"],
'(':["00010","00100","01000","01000","01000","00100","00010"],
')':["01000","00100","00010","00010","00010","00100","01000"],
"'":["00100","00100","01000","00000","00000","00000","00000"],
'&':["01100","10010","10100","01000","10101","10010","01101"],
'=':["00000","00000","11111","00000","11111","00000","00000"],
}

class Canvas:
    def __init__(self):
        self.px = bytearray(bytes(CREAM) * (W * H))
    def set(self, x, y, c):
        if 0 <= x < W and 0 <= y < H:
            i = (y * W + x) * 3
            self.px[i:i+3] = bytes(c)
    def rect(self, x, y, w, h, c):
        for yy in range(y, y + h):
            for xx in range(x, x + w):
                self.set(xx, yy, c)
    def frame(self, x, y, w, h, c, t=2):
        self.rect(x, y, w, t, c); self.rect(x, y + h - t, w, t, c)
        self.rect(x, y, t, h, c); self.rect(x + w - t, y, t, h, c)
    def text(self, x, y, s, scale, c):
        cx = x
        for ch in s.upper():
            g = FONT.get(ch, FONT[' '])
            for r, row in enumerate(g):
                for col, bit in enumerate(row):
                    if bit == '1':
                        self.rect(cx + col * scale, y + r * scale, scale, scale, c)
            cx += 6 * scale
        return cx - x
    def textw(self, s, scale):
        return len(s) * 6 * scale - scale
    def center(self, y, s, scale, c):
        self.text((W - self.textw(s, scale)) // 2, y, s, scale, c)
    def wrap(self, x, y, s, scale, c, maxw, leading=None):
        if leading is None:
            leading = 8 * scale
        words = s.upper().split()
        line = ""
        for wd in words:
            trial = (line + " " + wd).strip()
            if self.textw(trial, scale) <= maxw or not line:
                line = trial
            else:
                self.text(x, y, line, scale, c)
                y += leading
                line = wd
        if line:
            self.text(x, y, line, scale, c)
            y += leading
        return y

def save_png(cv, path):
    raw = bytearray()
    stride = W * 3
    for y in range(H):
        raw.append(0)
        raw += cv.px[y * stride:(y + 1) * stride]
    def chunk(tag, data):
        c = struct.pack(">I", len(data)) + tag + data
        return c + struct.pack(">I", zlib.crc32(tag + data) & 0xffffffff)
    png = b"\x89PNG\r\n\x1a\n"
    png += chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0))
    png += chunk(b"IDAT", zlib.compress(bytes(raw), 9))
    png += chunk(b"IEND", b"")
    with open(path, "wb") as f:
        f.write(png)

KEYS = [
    ("2", "KYIV NIGHT DEAD"), ("62", "PAPUA TOLL"), ("-6K", "US JOBS NOV"),
    ("6.00%", "RBI REPO"), ("EUR1.79BN", "EU TO UKRAINE"), ("-2.37%", "NASDAQ CLOSE"),
]

CARDS = [
    ("KYIV MOURNS, THEN NIGHT STRIKE KILLS 2", "REUTERS", "REPORTED", RED),
    ("US JOBS FALL 6,000; JOBLESS 4.0%", "BLS/REUTERS", "REPORTED", BLUE),
    ("RBI RAISES REPO 50BP TO 6.00%", "HINDU BUSLINE", "REPORTED", GREEN),
    ("PAPUA TOLL RISES TO 62", "AP/POLICE", "REPORTED", ORANGE),
    ("EU SENDS EUR1.79BN TO UKRAINE", "EU COMMISSION", "OFFICIAL", BLUE),
    ("SAROV BLAST DISCLOSED; 5 DEAD", "AP", "REPORTED", PURPLE),
    ("MERCOSUR SUMMIT: LULA RED LINE", "REUTERS", "REPORTED", TEAL),
    ("HORMUZ TANKER MINE CLAIM", "REUTERS", "CLAIM", RED),
    ("TRUMP DEFENDS NVIDIA HUANG", "USA TODAY", "REPORTED", BLUE),
    ("US STOCKS FALL; CHIPS -6.40%", "AP", "REPORTED", PURPLE),
    ("ODISHA DEATHS AT LEAST 25", "REUTERS", "REPORTED", ORANGE),
    ("DUTERTE TESTIFIES; DEFENSE RESTS", "XINHUA", "REPORTED", GREEN),
    ("TSMC BREAKS GROUND ON FAB 5", "REUTERS", "REPORTED", TEAL),
]

ALSO = [
    "RUBIO: RUSSIA NOT SERIOUS ON PEACE",
    "STRONGEST EL NINO TO PEAK",
    "GAZA FLOOD KILLS CHILD",
    "SUDAN AID SITE DRONE STRIKE",
    "SYRIA NAVY CHIEF AMONG 4 DEAD",
    "JAPAN GOES SMALL ON SOLAR",
    "PHILIPPINES EYES TEJAS AND UPI",
    "HASINA: RETURN BY 31 DEC",
    "CANADA JOBS +23,900; 6.4%",
    "TRUMP KEYNOTES REAGAN FORUM",
    "ECB LANE WARNS ON FISCAL",
    "MACRON-BURNHAM ROW ESCALATES",
    "TRUMP NOBEL OUSTER PUSH",
    "EU-MERCOSUR TRADE TALKS",
    "JHARKHAND WORKERS STRANDED",
    "CHANNEL ONE REPORTER ARRESTED",
    "BITCOIN QUANTUM DEFENCE",
    "SPAIN SHIFTS RIGHT",
    "EISENKOT MINORITY PATH",
    "INDIA RARE-EARTH INCENTIVES",
    "ETHEREUM FALLS 7.8%",
    "TIGER WOODS RETURN",
    "TESLA HOLDERS PRAISE ROBOTS",
    "INS DEGA RAFALES",
    "ANTHROPIC INDIA AI LAB",
    "CHESS GAME 8 DRAWN",
    "KENYA IEBC POLL TECH",
    "UGANDA MOURNS CHAMELEONE",
    "DOORDASH BREACH",
    "AMAZON CRIME 423 TOWNS",
]

PINS = [(300, 45), (70, 45), (355, 68), (445, 102), (282, 38), (332, 32),
        (150, 112), (338, 56), (95, 62), (118, 48), (362, 78), (425, 78), (130, 70)]

def card(cv, x, y, w, h, idx, head, src, status, color, big=False):
    cv.rect(x, y, w, h, WHITE)
    cv.frame(x, y, w, h, BLACK, 2)
    cv.rect(x, y, w, 18, color)
    cv.text(x + 6, y + 4, str(idx), 2, WHITE)
    cv.text(x + w - cv.textw(status, 1) - 6, y + 6, status, 1, WHITE)
    sc = 2 if big else 1
    yy = cv.wrap(x + 8, y + 26, head, sc, BLACK, w - 16, leading=8 * sc)
    ix = x + w - 58
    iy = y + h - 34
    for b in range(3):
        cv.rect(ix + b * 16, iy + (2 - b) * 5, 10, 10 + b * 5, color)
    cv.rect(ix + 52, iy, 6, 6, color)
    cv.text(x + 8, y + h - 14, src, 1, GRAY)

def main():
    cv = Canvas()
    cv.rect(0, 0, W, 44, NAVY)
    cv.center(10, "THE WORLD IN ONE DAY", 3, WHITE)
    cv.center(54, "FRIDAY", 7, BLACK)
    cv.center(112, "4 DECEMBER 2026", 6, BLACK)
    cv.rect(0, 168, W, 30, RED)
    cv.center(176, "KYIV NIGHT STRIKE | US JOBS FALL | RBI HIKES | EU FUNDS UKRAINE", 2, WHITE)
    cv.rect(0, 198, W, 26, BLACK)
    cv.center(204, "43 STORIES | 10 REGIONS | 20 FIELDS", 2, WHITE)
    kw = W // 6
    for i, (num, lab) in enumerate(KEYS):
        x = i * kw
        cv.rect(x + 3, 230, kw - 6, 52, WHITE)
        cv.frame(x + 3, 230, kw - 6, 52, BLACK, 2)
        cv.text(x + (kw - cv.textw(num, 2)) // 2, 238, num, 2, RED if i % 2 == 0 else NAVY)
        cv.text(x + (kw - cv.textw(lab, 1)) // 2, 262, lab, 1, BLACK)
    cv.rect(0, 288, W, 24, NAVY)
    cv.center(294, "FRI IN UTC: 04:30 RBI | 13:30 US JOBS | EVENING KYIV | LATER TSMC + FORUM", 1, WHITE)
    for i in range(3):
        n, head, src, st, col = i + 1, *CARDS[i]
        card(cv, 8 + i * 338, 320, 330, 118, n, head, src, st, col, big=True)
    for r in range(2):
        for c in range(5):
            i = 3 + r * 5 + c
            n, head, src, st, col = i + 1, *CARDS[i]
            card(cv, 8 + c * 203, 446 + r * 104, 196, 96, n, head, src, st, col)
    my = 662
    cv.rect(8, my, 500, 150, (210, 225, 240))
    cv.frame(8, my, 500, 150, BLACK, 2)
    cv.text(16, my + 6, "WHERE IT HAPPENED", 2, NAVY)
    for lx, ly, lw, lh in [(40, 34, 150, 46), (120, 84, 70, 42), (255, 30, 120, 34),
                           (270, 68, 80, 44), (350, 52, 130, 52), (425, 96, 55, 22)]:
        cv.rect(8 + lx, my + ly, lw, lh, (190, 210, 190))
    for i, (px, py) in enumerate(PINS):
        x = 8 + px
        y = my + py
        cv.rect(x, y, 16, 16, RED)
        cv.text(x + 2, y + 2, str(i + 1), 1, WHITE)
    cv.text(16, my + 132, "PINS 1-13 = CARDS ABOVE", 1, BLACK)
    cv.rect(516, my, 500, 150, WHITE)
    cv.frame(516, my, 500, 150, BLACK, 2)
    cv.text(524, my + 6, "HOW SURE", 2, NAVY)
    yy = my + 30
    for lab, desc in [("OFFICIAL", "GOVT OR BODY STATEMENT"), ("REPORTED", "NAMED NEWS SOURCE"),
                      ("CLAIM", "UNVERIFIED CLAIM"), ("SOURCES", "PRINTED ON EACH CARD")]:
        yy = cv.wrap(524, yy, lab + ": " + desc, 1, BLACK, 484)
    yy = cv.wrap(524, yy + 4, "TSMC TOTAL DISPUTED; HORMUZ UNVERIFIED", 1, RED, 484)
    ay = 820
    cv.text(8, ay, "ALSO ON FRIDAY 4 DECEMBER", 2, NAVY)
    for c in range(3):
        x = 8 + c * 338
        yy = ay + 22
        for r in range(10):
            i = c * 10 + r
            yy = cv.wrap(x, yy, str(i + 14) + ". " + ALSO[i], 1, BLACK, 330)
    dy = 950
    cv.rect(8, dy, 1008, 44, RED)
    cv.text(16, dy + 4, "DATE CHECK", 2, WHITE)
    cv.wrap(16, dy + 24, "KYIV MALL HIT WAS 3 DEC; 4 DEC MOURNING + NIGHT STRIKE COUNTED. SAROV HIT 3 DEC NIGHT, DISCLOSED 4 DEC.", 1, WHITE, 990)
    cv.center(1002, "FRIDAY 4 DECEMBER 2026 - ONE DAY, AS REPORTED", 1, NAVY)
    out = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out, exist_ok=True)
    save_png(cv, os.path.join(out, "entry.png"))

if __name__ == "__main__":
    main()

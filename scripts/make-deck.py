"""Build the Kabbu Katavu pitch deck from the live app's own numbers and real screenshots.

    node scripts/make-results.mjs     # numbers -> data/results.json
    DYLD_LIBRARY_PATH=/opt/homebrew/lib uv run --no-project --with python-pptx --with pillow python scripts/make-deck.py

Output: docs/Kabbu-Katavu-Pitch.pptx. Screenshots: docs/img/kabbu-*.png.
"""
import json
import tempfile
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont, features
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import PP_ALIGN
from pptx.util import Inches, Pt

ROOT = Path(__file__).resolve().parent.parent
SHOTS = ROOT / "docs" / "img"
OUT = ROOT / "docs" / "Kabbu-Katavu-Pitch.pptx"
R = json.loads((ROOT / "docs" / "data" / "results.json").read_text())
APP = "incandescent-bienenstitch-3d1560.netlify.app"
APP_URL = "https://" + APP

BG = RGBColor(6, 24, 14)
CARD = RGBColor(14, 40, 24)
CARD_HI = RGBColor(18, 64, 36)
LINE = RGBColor(34, 74, 48)
WHITE = RGBColor(240, 247, 242)
MUTED = RGBColor(170, 192, 178)
DIM = RGBColor(110, 132, 118)
GREEN = RGBColor(74, 222, 128)
CANE = RGBColor(250, 204, 21)
RED = RGBColor(252, 165, 165)
FONT = "Arial"
MONO = "Courier New"
KN_FONT_FILE = "/System/Library/Fonts/Supplemental/Kannada Sangam MN.ttc"
if not features.check("raqm"):
    raise SystemExit("Kannada letters need text shaping: brew install fribidi, then run with DYLD_LIBRARY_PATH=/opt/homebrew/lib")
TMP = Path(tempfile.mkdtemp())

T, P, S, WI = R["today"], R["plan"], R["settings"], R["whatIf"]
D1, ST = R["dayOne"], R["story"]
MSG = f"{ST['name']}, your cane cutting day is {ST['cuts'][0]['day']}. About {ST['tonnes']:g} tonnes to the mill. It will be crushed the same day."


def inr(n):
    s = str(int(round(n)))
    if len(s) <= 3:
        return s
    head, tail, parts = s[:-3], s[-3:], []
    while len(head) > 2:
        parts.insert(0, head[-2:])
        head = head[:-2]
    if head:
        parts.insert(0, head)
    return ",".join(parts) + "," + tail


def short(name):
    return name.split("(")[0].strip()


prs = Presentation()
prs.slide_width, prs.slide_height = Inches(13.333), Inches(7.5)
BLANK = prs.slide_layouts[6]
NSLIDES = 13
count = 0


def slide(n_label=True):
    global count
    count += 1
    s = prs.slides.add_slide(BLANK)
    s.background.fill.solid()
    s.background.fill.fore_color.rgb = BG
    if n_label:
        icon(s, 0.55, 7.0, 0.3)
        text(s, 0.92, 6.98, 4, 0.35, "Kabbu Katavu", 12, MUTED, True)
        text(s, 10.6, 6.98, 2.2, 0.35, f"{count} / {NSLIDES}", 12, DIM, align=PP_ALIGN.RIGHT)
    return s


def text(s, x, y, w, h, value, size=20, color=WHITE, bold=False, align=PP_ALIGN.LEFT, font=FONT):
    box = s.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    frame = box.text_frame
    frame.word_wrap = True
    for i, line in enumerate(value.split("\n")):
        p = frame.paragraphs[0] if i == 0 else frame.add_paragraph()
        p.alignment = align
        run = p.add_run()
        run.text = line
        run.font.size, run.font.bold, run.font.name = Pt(size), bold, font
        run.font.color.rgb = color
    return box


def rich(s, x, y, w, h, parts, size=18, align=PP_ALIGN.LEFT):
    """parts: list of lines; each line is a list of (text, color, bold)."""
    frame = s.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h)).text_frame
    frame.word_wrap = True
    for i, line in enumerate(parts):
        p = frame.paragraphs[0] if i == 0 else frame.add_paragraph()
        p.alignment = align
        for value, color, bold in line:
            run = p.add_run()
            run.text = value
            run.font.size, run.font.bold, run.font.name = Pt(size), bold, FONT
            run.font.color.rgb = color


def box(s, x, y, w, h, fill=CARD, line=LINE, radius=0.08, width=1):
    shape = s.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(x), Inches(y), Inches(w), Inches(h))
    shape.adjustments[0] = radius
    shape.fill.solid()
    shape.fill.fore_color.rgb = fill
    shape.line.color.rgb = line
    shape.line.width = Pt(width)
    shape.shadow.inherit = False
    return shape


def card(s, x, y, w, h, title, body, title_color=GREEN, title_size=22, body_size=15, line=LINE):
    box(s, x, y, w, h, line=line)
    text(s, x + 0.25, y + 0.15, w - 0.5, 0.7, title, title_size, title_color, True)
    text(s, x + 0.25, y + 0.2 + title_size / 72 * 1.45, w - 0.5, h - 0.6, body, body_size, MUTED)


def heading(s, kicker, value, color=GREEN):
    text(s, 0.7, 0.35, 12, 0.4, kicker.upper(), 14, color, True)
    text(s, 0.7, 0.68, 12, 0.9, value, 34, WHITE, True)


def kannada(s, x, y, value, size, color):
    scale = 4
    f = ImageFont.truetype(KN_FONT_FILE, size * scale, layout_engine=ImageFont.Layout.RAQM)
    l, t, r, b = f.getbbox(value)
    im = Image.new("RGBA", (r - l + 8, b - t + 8), (0, 0, 0, 0))
    ImageDraw.Draw(im).text((4 - l, 4 - t), value, font=f, fill=color + (255,))
    path = TMP / f"kn-{abs(hash((value, size)))}.png"
    im.save(path)
    s.shapes.add_picture(str(path), Inches(x), Inches(y), height=Inches(im.height / scale / 72))


def make_icon(n=512):
    im = Image.new("RGBA", (n, n), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, n - 1, n - 1), radius=n // 5, fill=(21, 128, 61, 255))
    for k, (x, top, lean) in enumerate([(0.36, 0.16, -0.05), (0.56, 0.24, 0.06)]):
        x0, y0, y1 = x * n, top * n, 0.86 * n
        for i in range(4):
            a = y0 + (y1 - y0) * i / 4
            b = y0 + (y1 - y0) * (i + 1) / 4 - n * 0.018
            dx = lean * n * (i / 4 - 0.5)
            d.rounded_rectangle((x0 + dx, a, x0 + dx + n * 0.1, b), radius=int(n * 0.03), fill=(250, 204, 21, 255))
        d.polygon([(x0 + n * 0.05, y0), (x0 - n * 0.16, y0 - n * 0.06), (x0 + n * 0.02, y0 + n * 0.06)], fill=(134, 239, 172, 255))
        d.polygon([(x0 + n * 0.05, y0), (x0 + n * 0.26, y0 - n * 0.08 + k * n * 0.03), (x0 + n * 0.09, y0 + n * 0.07)], fill=(134, 239, 172, 255))
    path = TMP / "icon.png"
    im.save(path)
    return path


ICON = make_icon()


def icon(s, x, y, size):
    s.shapes.add_picture(str(ICON), Inches(x), Inches(y), height=Inches(size))


def shot(s, name, x, y, w=None, h=None, crop=None):
    """Screenshot with a thin frame. crop = (left, top, right, bottom) as fractions."""
    src = SHOTS / f"kabbu-{name}.png"
    if crop:
        im = Image.open(src)
        W, H = im.size
        im = im.crop((int(crop[0] * W), int(crop[1] * H), int(crop[2] * W), int(crop[3] * H)))
        src = TMP / f"{name}-{abs(hash(crop))}.png"
        im.save(src)
    kw = {}
    if w:
        kw["width"] = Inches(w)
    if h:
        kw["height"] = Inches(h)
    pic = s.shapes.add_picture(str(src), Inches(x), Inches(y), **kw)
    pic.line.color.rgb = LINE
    pic.line.width = Pt(1.5)
    return pic


def link(s, x, y, w, label, size=18, align=PP_ALIGN.LEFT):
    tb = s.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(0.5))
    tb.click_action.hyperlink.address = APP_URL
    p = tb.text_frame.paragraphs[0]
    p.alignment = align
    run = p.add_run()
    run.text = label
    run.font.size, run.font.name, run.font.bold = Pt(size), FONT, True
    run.font.color.rgb = GREEN
    run.font.underline = True


def chip(s, x, y, w, value, color=CANE, size=14):
    box(s, x, y, w, 0.42, fill=RGBColor(30, 30, 10), line=color, radius=0.3)
    text(s, x + 0.1, y + 0.04, w - 0.2, 0.36, value, size, color, font=MONO, align=PP_ALIGN.CENTER)


# 1. Title
s = slide(False)
icon(s, 0.8, 1.0, 1.1)
text(s, 0.8, 2.35, 7.5, 1.0, "Kabbu Katavu", 58, WHITE, True)
kannada(s, 0.85, 3.45, "ಕಬ್ಬು ಕಟಾವು", 34, (250, 204, 21))
text(s, 0.8, 4.25, 7.2, 0.7, "The right farm, on the right day.", 28, GREEN)
text(s, 0.8, 5.0, 6.8, 1.2, "A season-long cane harvest planner for sugar mills.\nOne click turns the mill's farm list into a daily cutting plan.", 18, MUTED)
link(s, 0.8, 6.15, 7, f"Live: {APP}", 16)
text(s, 0.8, 6.6, 7, 0.4, "TiE LEAP Mysuru 2026  ·  Problem #11: cane harvest planning", 13, DIM)
shot(s, "cards", 7.45, 0.9, w=5.4, crop=(0.04, 0.0, 0.96, 0.6))
shot(s, "day1", 7.45, 4.25, w=5.4, crop=(0.05, 0.02, 0.95, 0.42))

# 2. Problem
s = slide()
heading(s, "The problem", "Cane is cut by queue, not by ripeness.", CANE)
card(s, 0.7, 1.75, 3.85, 2.05, "8 lakh t", "a season: what Mysugar (Mandya) can crush", CANE, 34, 16)
card(s, 4.74, 1.75, 3.85, 2.05, "~75,000 t", "crushed by Sept in 2024-25, against a target of 2.5 lakh t. The mill stopped in November.", RED, 34, 16)
card(s, 8.78, 1.75, 3.85, 2.05, "~25,000", "cane growers in Mandya and Mysuru live with this every season", CANE, 34, 16)
box(s, 0.7, 4.05, 11.93, 1.2, fill=CARD_HI, line=GREEN)
rich(s, 1.0, 4.2, 11.4, 1.0, [
    [("Case study in the brief:  ", GREEN, True), ("the mill plans 3,500 t a day, but supply swings between 2,000 and 4,000 t. A farmer waits five weeks for a cutting order. The season ends weeks early.", WHITE, False)],
], 19)
rich(s, 0.7, 5.5, 11.9, 0.8, [
    [("Why: ", CANE, True), ("cutting orders follow registration dates and contractor availability. Cut cane that waits dries out and loses weight, so farmers lose money and the mill sits idle on other days.", MUTED, False)],
], 16)
text(s, 0.7, 6.55, 11.9, 0.4, "Source: TiE LEAP Mysuru 2026, Problem Statement Brief #11, raised by Mysugar's CFO and General Manager (Technical).", 11, DIM)

# 3. Idea
s = slide()
heading(s, "The idea", "One click plans the whole season.")
steps = [("01", "Farm list", "planted date, variety, acres, yield, km to mill"),
         ("02", "Best window", "when each farm's cane is ripe"),
         ("03", "Daily plan", "who to cut, day by day, within mill capacity"),
         ("04", "Message", "a cutting date and tonnes for every farmer")]
for i, (n, a, b) in enumerate(steps):
    x = 0.7 + i * 3.08
    box(s, x, 1.75, 2.75, 2.1, fill=CARD_HI if i == 2 else CARD, line=GREEN)
    text(s, x + 0.22, 1.88, 1, 0.4, n, 14, GREEN, True)
    text(s, x + 0.22, 2.25, 2.4, 0.6, a, 24, WHITE, True)
    text(s, x + 0.22, 2.85, 2.35, 1.0, b, 14, MUTED)
    if i < 3:
        text(s, x + 2.76, 2.5, 0.35, 0.5, "›", 30, GREEN, True, PP_ALIGN.CENTER)
text(s, 0.7, 4.15, 6.0, 0.4, "Seven settings the mill already knows", 18, WHITE, True)
text(s, 0.7, 4.6, 6.1, 2.0,
     f"Season start ({S['start']}) and length ({S['days']} days)\nMill capacity ({S['mill']} t a day)  ·  harvest crews ({S['crew']} t a day)\n"
     f"Allowed early cutting ({S['early']} days)  ·  weight loss while waiting ({S['loss']}% a day)\nCane price (₹{S['price']:,} a tonne)", 14, MUTED)
shot(s, "settings", 6.95, 4.05, w=5.7, crop=(0.04, 0.12, 0.96, 0.62))

# 4. How it decides
s = slide()
heading(s, "How it decides", "Four simple rules, run for every day of the season.")
rules = [("1", "Best window", "Early: 10 to 12 months after planting. Mid-late: 12 to 14.", "planted + months × 30.44 days"),
         ("2", "Ready list", f"Ripe, or up to {S['early']} days before its window (a setting).", f"day ≥ window start − {S['early']}"),
         ("3", "Who goes first", "The window that closes soonest. If two tie, the farm nearer the mill.", "sort: window end, then km"),
         ("4", "How much today", "Only what both mill and crews can take. Big farms split over days.", f"min({S['mill']}, {S['crew']}) = {R['dayLimit']} t a day")]
for i, (n, a, b, rule) in enumerate(rules):
    y = 1.7 + i * 1.12
    box(s, 0.7, y, 11.93, 0.95)
    circ = s.shapes.add_shape(MSO_SHAPE.OVAL, Inches(0.92), Inches(y + 0.2), Inches(0.55), Inches(0.55))
    circ.fill.solid()
    circ.fill.fore_color.rgb = GREEN
    circ.line.fill.background()
    text(s, 0.92, y + 0.24, 0.55, 0.5, n, 18, BG, True, PP_ALIGN.CENTER)
    text(s, 1.7, y + 0.1, 4.5, 0.5, a, 22, WHITE, True)
    text(s, 1.7, y + 0.5, 6.4, 0.5, b, 14, MUTED)
    chip(s, 8.45, y + 0.26, 3.95, rule)
rich(s, 0.7, 6.2, 11.9, 0.6, [
    [("Compared with “Today”: ", CANE, True), ("every farm is cut on its first ripe day and the mill crushes first come, first served. Both are re-run on every click.", MUTED, False)],
], 15)

# 5. Why it's different
s = slide()
heading(s, "Why it's different", "From a queue to a plan.")
text(s, 3.55, 1.6, 4, 0.4, "TODAY", 13, RED, True)
text(s, 8.15, 1.6, 4, 0.4, "WITH KABBU KATAVU", 13, GREEN, True)
diff = [("Who is cut first", "registration date, contractor availability", "ripeness window, then distance"),
        ("How much a day", "whatever arrives: 2,000 to 4,000 t swings", f"exactly what mill and crews can take ({R['dayLimit']} t)"),
        ("Does the farmer know?", "waits for a cutting order (five weeks in the brief)", "a dated message with his tonnes"),
        ("Harvest gangs", "moved between fields without a clear plan", "a printed list of farms for every day"),
        ("If the mill slows down", "the season ends weeks early (the brief)", "change one number, re-plan the season")]
for i, (a, t0, t1) in enumerate(diff):
    y = 1.95 + i * 0.8
    box(s, 0.7, y, 11.93, 0.68)
    text(s, 0.95, y + 0.17, 2.6, 0.4, a, 15, WHITE, True)
    text(s, 3.55, y + 0.17, 4.5, 0.4, t0, 14, RED)
    text(s, 8.15, y + 0.17, 4.4, 0.4, t1, 14, GREEN, True)
rich(s, 0.7, 6.1, 11.9, 0.6, [[("Inside the constraints: ", CANE, True), ("no sensors, no new staff, no internet once saved. It works from the farm list every mill already keeps.", MUTED, False)]], 15)

# 6. Product tour
s = slide()
heading(s, "The product", "Everything a mill office needs, on one page.")
grid = [("cards", (0.04, 0.0, 0.96, 0.56), "Today vs with the plan", "wait, weight lost, unused capacity, season length"),
        ("chart", (0.04, 0.0, 0.96, 0.62), "The waiting pile", f"today peaks at {R['peak']['tonnes']:,} t on {R['peak']['date']}"),
        ("day1", (0.04, 0.0, 0.96, 0.62), "Daily cutting plan", "who to cut each day; download as CSV or print"),
        ("farm", (0.04, 0.02, 0.96, 0.62), "Every farm", "planted, variety, best window, cut date, status, message")]
for i, (name, crop, a, b) in enumerate(grid):
    x, y = 0.7 + (i % 2) * 6.08, 1.6 + (i // 2) * 2.4
    shot(s, name, x, y, w=3.9, crop=crop)
    text(s, x + 4.05, y + 0.05, 1.95, 0.8, a, 17, WHITE, True)
    text(s, x + 4.05, y + 0.85, 1.9, 1.3, b, 13, MUTED)
text(s, 0.7, 6.55, 11.9, 0.4, "Also: copy a farmer message in one click  ·  paste or open your own farm list, with line-by-line checks  ·  settings and list saved in the browser", 13, GREEN)

# 7. Live demo
s = slide()
heading(s, "Live demo", "Five clicks, on the real app, right now.")
link(s, 0.7, 1.55, 11.9, APP_URL, 24)
clicks = [("Make Plan", "cards and the waiting-pile chart update"),
          ("Daily cutting plan", "day one: who is cut, and why"),
          ("Basavaraj N.'s row", "planted, window, cut date, Copy message"),
          ("Mill 150 → 120", "plan again: waiting still 0 days"),
          ("Paste a wrong row", "the error names the line")]
for i, (a, b2) in enumerate(clicks):
    x = 0.7 + i * 2.43
    box(s, x, 2.35, 2.25, 2.6, fill=CARD_HI if i == 2 else CARD, line=GREEN)
    circ = s.shapes.add_shape(MSO_SHAPE.OVAL, Inches(x + 0.22), Inches(2.55), Inches(0.55), Inches(0.55))
    circ.fill.solid()
    circ.fill.fore_color.rgb = GREEN
    circ.line.fill.background()
    text(s, x + 0.22, 2.59, 0.55, 0.5, str(i + 1), 18, BG, True, PP_ALIGN.CENTER)
    text(s, x + 0.2, 3.3, 1.95, 0.8, a, 18, WHITE, True)
    text(s, x + 0.2, 4.05, 1.95, 0.9, b2, 13, MUTED)
text(s, 0.7, 5.3, 11.9, 0.5, "No Wi-Fi? The page also runs from a saved copy, and the recorded 2:57 demo video shows every step.", 15, MUTED)

# 8. Dry run
s = slide()
heading(s, "Dry run", f"Day one, {D1['date']}: who gets cut, and why.")
cols = [("Farm", 2.0), ("Window ends", 1.5), ("km", 0.7), ("Cut today", 1.2), ("Why", 3.25)]
x0, y0 = 0.7, 1.7
x = x0
for name, w in cols:
    text(s, x + 0.1, y0, w, 0.4, name.upper(), 12, DIM, True)
    x += w
why = ["window closes first", "ties on 13 Dec, but nearer", f"fills the day; other {D1['farms'][2]['tonnes'] - D1['farms'][2]['cutToday']:.1f} t next days"]
for i, f in enumerate(D1["farms"]):
    y = y0 + 0.42 + i * 0.68
    box(s, x0, y, sum(w for _, w in cols), 0.58, fill=CARD_HI if i == 0 else CARD)
    vals = [short(f["name"]), f["windowEnd"][:-5], str(f["km"]), f"{f['cutToday']:g} t", why[i]]
    x = x0
    for (name, w), v in zip(cols, vals):
        text(s, x + 0.1, y + 0.12, w - 0.1, 0.4, v, 15 if name != "Why" else 13, GREEN if name == "Cut today" else (WHITE if name != "Why" else MUTED), name == "Farm")
        x += w
yt = y0 + 0.42 + 3 * 0.68
rich(s, x0, yt, 8.6, 0.5, [[("= ", CANE, True), (f"{D1['crushed']:g} t", CANE, True), (f"  ·  exactly the day limit, min({S['mill']}, {S['crew']})  ·  mill 100% used", MUTED, False)]], 16)
text(s, 0.7, 4.75, 8.6, 0.4, f"One farmer's journey: {short(ST['name'])}, {ST['village']}, {ST['km']} km", 18, WHITE, True)
journey = [(f"Planted\n{ST['planted'][8:].lstrip('0')} Oct 2025", MUTED), (f"Window opens\n{ST['windowStart']}", GREEN), (f"Cut\n{ST['cuts'][0]['day']}", CANE), (f"Window closes\n{ST['windowEnd']}", GREEN)]
for i, (v, col) in enumerate(journey):
    xx = 0.7 + i * 2.18
    box(s, xx, 5.2, 2.0, 0.85, line=col)
    text(s, xx + 0.1, 5.25, 1.8, 0.8, v, 13, col, True, PP_ALIGN.CENTER)
    if i < 3:
        text(s, xx + 1.98, 5.36, 0.22, 0.5, "›", 20, DIM, True, PP_ALIGN.CENTER)
text(s, 0.7, 6.15, 8.6, 0.6, f"Mid-late variety: +12 to 14 months.  {ST['acres']} acres × {ST['yield']} t = {ST['tonnes']} t, all cut on day one, inside the window.", 13, MUTED)
box(s, 9.75, 1.7, 2.88, 3.4, fill=RGBColor(250, 250, 247), line=GREEN, width=2)
hdr = box(s, 9.75, 1.7, 2.88, 0.55, fill=RGBColor(21, 128, 61), line=GREEN, radius=0.2)
text(s, 9.9, 1.78, 2.8, 0.4, "Message to the farmer", 14, WHITE, True)
text(s, 9.9, 2.4, 2.6, 2.6, MSG, 15, RGBColor(30, 30, 30))
text(s, 9.75, 5.25, 2.88, 1.1, "Copied in one click from the farm table, exactly as the live app writes it.", 12, MUTED)

# 9. Results
s = slide()
heading(s, "Results", "Same farms, same mill. Only the order changed.")
text(s, 4.2, 1.6, 2, 0.4, "TODAY", 13, RED, True)
text(s, 6.3, 1.6, 2, 0.4, "WITH PLAN", 13, GREEN, True)
rows = [("Average wait at the mill", f"{T['wait']} days", f"{P['wait']:g} days"),
        ("Cane weight lost", f"{T['lossTonnes']} t", f"{P['lossTonnes']:g} t"),
        ("Mill capacity left unused", f"{T['unused']:,} t", f"{P['unused']} t"),
        ("Season finished in", f"{T['finish']} days", f"{P['finish']} days"),
        ("Cane cut after its window", f"{T['late']:g} t", f"{P['late']:g} t")]
for i, (a, b, c) in enumerate(rows):
    y = 2.0 + i * 0.78
    box(s, 0.7, y, 7.5, 0.66)
    text(s, 0.95, y + 0.14, 3.3, 0.4, a, 16, WHITE)
    text(s, 4.2, y + 0.1, 2, 0.45, b, 22, RED, True)
    text(s, 6.3, y + 0.1, 2, 0.45, c, 22, GREEN, True)
rich(s, 0.7, 6.0, 7.6, 0.5, [[(f"₹{inr(R['rupeesLostToday'])}", GREEN, True), (f" of cane weight stays with farmers ({S['loss']}% a day at ₹{S['price']:,} a tonne)", MUTED, False)]], 15)
box(s, 8.55, 1.6, 4.08, 4.9, line=CANE, width=1.5)
text(s, 8.85, 1.8, 3.6, 0.4, "THE HONEST TRADE-OFF", 13, CANE, True)
text(s, 8.85, 2.15, 3.6, 1.2, f"{R['earlyShare']}%", 72, CANE, True)
text(s, 8.85, 3.45, 3.55, 1.2, f"of cane ({P['early']:,} t) is cut up to {S['early']} days early to keep the mill full.", 16, WHITE)
text(s, 8.85, 4.6, 3.55, 1.6, f"{R['farmsCutEarly']} farms start early, {R['farmsInWindow']} start inside their window. The early limit is one setting: set it to 0 and nobody is cut early.", 13, MUTED)
text(s, 0.7, 6.5, 11.9, 0.4, f"Sample season: {R['farms']} made-up farms near Mandya ({R['totalTonnes']:,} t), default settings. Every number is computed by the live app.", 11, DIM)

# 10. Stress tests
s = slide()
heading(s, "Stress tests", "A slower mill. A wrong row. Still a clean plan.")
shot(s, "whatif", 0.7, 1.65, w=6.0, crop=(0.04, 0.0, 0.96, 0.55))
text(s, 0.7, 4.2, 6.0, 0.4, f"Mill capacity {S['mill']} → {WI['mill']} t a day: one number changed", 16, WHITE, True)
rich(s, 0.7, 4.65, 6.0, 1.0, [
    [("Today: ", RED, True), (f"cane waits {WI['today']['wait']} days, {WI['today']['lossTonnes']:,} t lost (₹{inr(WI['rupeesLostToday'])})", MUTED, False)],
    [("With plan: ", GREEN, True), (f"{WI['plan']['wait']:g} days waiting, {WI['plan']['lossTonnes']:g} t lost. Season {WI['plan']['finish']} days.", MUTED, False)],
], 14)
shot(s, "own", 7.0, 1.65, w=5.63, crop=(0.04, 0.3, 0.96, 0.78))
text(s, 7.0, 4.2, 5.6, 0.4, "Bring your own farm list", 16, WHITE, True)
text(s, 7.0, 4.65, 5.6, 1.3, "Paste or open a CSV. Every row is checked before planning, and a bad row names its line:", 14, MUTED)
chip(s, 7.0, 5.4, 5.6, "Line 4: variety must be early or mid", CANE, 13)
text(s, 7.0, 5.95, 5.6, 0.5, "Fix the row and press Use this list: “Using 6 farms.”", 13, GREEN)

# 11. Who uses it
s = slide()
heading(s, "Who uses it", "Built for the people in the field, not just the office.")
people = [("Cane office clerk", "at the mill", "Opens one page on the office computer, pastes the farm list, presses Make Plan, prints the day's list."),
          ("Field staff and gangs", "in the villages", "Get a printed daily plan or the CSV: date, farm, village, tonnes. No app, no login."),
          ("Farmer", "on a basic phone", f"Gets one short message with his date and tonnes: {len(MSG)} characters, so it fits in one text. No smartphone needed.")]
for i, (a, sub, b2) in enumerate(people):
    x = 0.7 + i * 4.05
    box(s, x, 1.7, 3.8, 2.75, fill=CARD_HI if i == 2 else CARD, line=GREEN)
    text(s, x + 0.25, 1.85, 3.4, 0.5, a, 22, WHITE, True)
    text(s, x + 0.25, 2.35, 3.4, 0.4, sub.upper(), 12, GREEN, True)
    text(s, x + 0.25, 2.8, 3.35, 1.6, b2, 15, MUTED)
text(s, 0.7, 4.7, 11.9, 0.4, "Clear for everyone", 18, WHITE, True)
text(s, 0.7, 5.1, 11.9, 1.2, "Plain words, no jargon  ·  red for today, green for the plan  ·  status tags like “In best window” and “Early by 9 days”\n"
     "Errors name the exact line  ·  labelled inputs, keyboard-friendly tables, screen reader updates, print view", 14, MUTED)
rich(s, 0.7, 6.2, 11.9, 0.5, [[("Honest gap: ", CANE, True), ("the message is in English today. The same message in Kannada, sent as a text, is the next step.", MUTED, False)]], 14)

# 12. Impact and scale
s = slide()
heading(s, "Impact and scale", "Costs nothing to run. Any mill, any taluk.")
text(s, 0.7, 1.6, 5, 0.4, "VALUE IN ONE SAMPLE SEASON", 13, CANE, True)
vals = [(f"₹{inr(R['rupeesLostToday'])}", "of cane weight stays with farmers"),
        (f"{T['finish'] - P['finish']} days", f"shorter crushing season ({T['finish']} → {P['finish']})"),
        (f"{T['unused']:,} → {P['unused']} t", "mill capacity left unused")]
for i, (a, b2) in enumerate(vals):
    y = 2.0 + i * 1.18
    box(s, 0.7, y, 4.9, 1.02)
    text(s, 0.95, y + 0.1, 4.5, 0.5, a, 26, GREEN, True)
    text(s, 0.95, y + 0.6, 4.5, 0.4, b2, 13, MUTED)
facts = [("Affordable", "₹0 to run: one web page, free hosting, no server, no login."),
         ("Who runs it after the hackathon", "the mill's cane office; one person updates the list each season."),
         ("Field-ready", "any office computer, offline once saved; plan prints for gangs."),
         ("Replicable", "any mill, any taluk: its own list, capacity, crews and price.")]
for i, (a, b2) in enumerate(facts):
    y = 2.0 + i * 0.9
    box(s, 5.85, y, 6.78, 0.78)
    text(s, 6.1, y + 0.08, 6.4, 0.35, a, 15, GREEN, True)
    text(s, 6.1, y + 0.4, 6.4, 0.35, b2, 13, MUTED)
box(s, 0.7, 5.75, 11.93, 0.75, fill=CARD_HI, line=GREEN)
rich(s, 0.95, 5.88, 11.5, 0.5, [[("Path: ", CANE, True), ("one Mysugar zone  →  all of Mysugar (5.44 lakh t contracted, 2026-27)  →  other Mandya and Mysuru mills", WHITE, False)]], 16)

# 13. Limits, next, close
s = slide()
heading(s, "Honest limits and next steps", "What it does not do yet, and where it goes next.")
card(s, 0.7, 1.7, 5.85, 3.2, "Limits today", "• Sample farms are made up; real mill data is next\n• Windows come from variety, not field sugar (Brix)\n• Crews are one daily total, not separate gangs\n• Messages are copied, not sent by SMS", RED, 22, 17)
card(s, 6.78, 1.7, 5.85, 3.2, "Next", "• Group farms by village so gangs travel less\n• Field sugar readings to fine-tune windows\n• Kannada SMS straight to farmers\n• Pilot with one Mysugar zone for a season", GREEN, 22, 17)
box(s, 0.7, 5.25, 11.93, 1.4, fill=CARD_HI, line=GREEN)
icon(s, 0.95, 5.47, 0.95)
text(s, 2.1, 5.38, 10.3, 0.6, "Kabbu Katavu: the right farm, on the right day.", 24, WHITE, True)
link(s, 2.1, 5.98, 8, f"Try it now: {APP}", 18)

OUT.parent.mkdir(parents=True, exist_ok=True)
prs.save(OUT)
print("WROTE", OUT, count, "slides")

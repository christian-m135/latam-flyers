import os, sys
# The renderer is shared by both flyer repos and lives in the meta-campaign skill.
sys.path.insert(0, os.environ.get("FLYER_RENDERER") or os.path.join(
    os.path.expanduser("~"), ".claude", "skills", "meta-campaign", "renderer"))
from PIL import Image, ImageDraw
import math
import flyer_common as fc
fc.use_brand("latam")
from flyer_common import *

SLUG = "customer-service-french"

# Three candidates for Customer Service Representative (French + English).


def headset_motif(img, cx, cy, w, h, label_room=True):
    """Call-center headset in elevation: headband, ear cups, mic boom and sound waves - phone support."""
    d = ImageDraw.Draw(img)
    x0, y0 = cx - w // 2, cy - h // 2
    x1, y1 = cx + w // 2, cy + h // 2
    def px(f): return x0 + (x1 - x0) * f
    def py(f): return y0 + (y1 - y0) * f
    for i in range(1, 5):
        d.line([(x0, py(i / 5)), (x1, py(i / 5))], fill=FAINT, width=1)
    # headband: outer and inner arc
    ax0, ax1 = px(0.18), px(0.82)
    d.arc([ax0, py(0.04), ax1, py(0.04) + (ax1 - ax0)], 180, 360, fill=STRUCT, width=3)
    d.arc([ax0 + 14, py(0.04) + 14, ax1 - 14, py(0.04) + (ax1 - ax0) - 14], 180, 360, fill=FAINT, width=3)
    arc_mid_y = py(0.04) + (ax1 - ax0) / 2
    # ear cups
    cw, ch = w * 0.14, h * 0.30
    for (lx, side) in ((ax0, -1), (ax1, 1)):
        d.line([(lx, arc_mid_y), (lx, py(0.50))], fill=STRUCT, width=3)
        bx0 = lx - cw / 2
        d.rounded_rectangle([bx0, py(0.48), bx0 + cw, py(0.48) + ch], radius=14, outline=STRUCT, width=3)
        d.line([(bx0 + cw * 0.30, py(0.54)), (bx0 + cw * 0.30, py(0.48) + ch - h * 0.06)], fill=FAINT, width=3)
    # mic boom from the left cup to the mouth
    mx, my = ax0, py(0.48) + ch
    bx, by = px(0.46), py(0.93)
    d.line([(mx, my - 6), (mx + w * 0.03, by), (bx, by)], fill=STRUCT, width=3)
    d.rounded_rectangle([bx, by - 9, bx + w * 0.10, by + 9], radius=9, outline=ACCENT, width=3)
    # sound waves on the right
    sx, sy = ax1 + cw / 2 + 10, py(0.48) + ch / 2
    for i, r in enumerate((16, 30, 44)):
        d.arc([sx - r, sy - r, sx + r, sy + r], -40, 40, fill=ACCENT, width=3)
    dimension_line(d, ax0 - cw / 2 - 24, py(0.48), ax0 - cw / 2 - 24, py(0.48) + ch)
    return (x0, y0, x1, y1)


def chat_motif(img, cx, cy, w, h, label_room=True):
    """A support chat: customer and agent bubbles alternating, a typing indicator, a resolved tick - chat support."""
    d = ImageDraw.Draw(img)
    x0, y0 = cx - w // 2, cy - h // 2
    x1, y1 = cx + w // 2, cy + h // 2
    def px(f): return x0 + (x1 - x0) * f
    def py(f): return y0 + (y1 - y0) * f
    # the window frame
    d.rounded_rectangle([x0, y0, x1, y1], radius=14, outline=STRUCT, width=3)
    d.line([(x0, py(0.12)), (x1, py(0.12))], fill=STRUCT, width=2)
    for i in range(3):
        d.ellipse([px(0.05) + i * 16 - 4, py(0.06) - 4, px(0.05) + i * 16 + 4, py(0.06) + 4], outline=STRUCT, width=2)

    def bubble(bx0, by0, bw, bh, right, rules):
        d.rounded_rectangle([bx0, by0, bx0 + bw, by0 + bh], radius=12,
                            outline=ACCENT if right else STRUCT, width=3)
        tx = bx0 + bw - 18 if right else bx0 + 18
        d.line([(tx, by0 + bh), (tx + (10 if right else -10), by0 + bh + 12), (tx + (-6 if right else 6), by0 + bh)],
               fill=ACCENT if right else STRUCT, width=3)
        for i, ln in enumerate(rules):
            ly = by0 + bh * (i + 1) / (len(rules) + 1)
            d.line([(bx0 + 14, ly), (bx0 + 14 + (bw - 28) * ln, ly)], fill=FAINT, width=3)

    bubble(px(0.06), py(0.18), w * 0.56, h * 0.16, False, (0.9, 0.6))
    bubble(px(0.38), py(0.42), w * 0.56, h * 0.16, True, (0.85, 0.55))
    bubble(px(0.06), py(0.66), w * 0.40, h * 0.11, False, (0.7,))
    # typing indicator, agent side
    ty = py(0.88)
    d.rounded_rectangle([px(0.70), ty - 14, px(0.94), ty + 14], radius=14, outline=ACCENT, width=2)
    for i in range(3):
        dx = px(0.75) + i * w * 0.07
        d.ellipse([dx - 4, ty - 4, dx + 4, ty + 4], fill=ACCENT)
    # resolved tick beside the last customer bubble
    r = w * 0.055
    tx, tcy = px(0.56), py(0.715)
    d.ellipse([tx - r, tcy - r, tx + r, tcy + r], outline=ACCENT, width=3)
    d.line([(tx - r * 0.45, tcy), (tx - r * 0.10, tcy + r * 0.38), (tx + r * 0.48, tcy - r * 0.38)], fill=STRUCT, width=3)
    dimension_line(d, x0 - 24, py(0.18), x0 - 24, py(0.77))
    return (x0, y0, x1, y1)


def callflow_motif(img, cx, cy, w, h, label_room=True):
    """Call-routing flowchart: an inbound call, a routing diamond, resolve or escalate - call-center workflow."""
    d = ImageDraw.Draw(img)
    x0, y0 = cx - w // 2, cy - h // 2
    x1, y1 = cx + w // 2, cy + h // 2
    def px(f): return x0 + (x1 - x0) * f
    def py(f): return y0 + (y1 - y0) * f
    for i in range(1, 4):
        d.line([(px(i / 4), y0), (px(i / 4), y1)], fill=FAINT, width=1)
    # inbound call: a handset glyph in a circle
    r = h * 0.10
    hx, hy = px(0.5), py(0.10)
    d.ellipse([hx - r, hy - r, hx + r, hy + r], outline=STRUCT, width=3)
    hr = r * 0.52                                   # a small headset inside the circle
    d.arc([hx - hr, hy - hr, hx + hr, hy + hr], 180, 360, fill=ACCENT, width=3)
    for sx in (-1, 1):
        d.rounded_rectangle([hx + sx * hr - 5, hy - 2, hx + sx * hr + 5, hy + hr * 0.75], radius=4,
                            outline=ACCENT, width=3)
    d.line([(hx - hr, hy + hr * 0.75), (hx - hr * 0.2, hy + hr * 0.95)], fill=ACCENT, width=2)
    # routing diamond (language / issue)
    dy, dr = py(0.40), h * 0.11
    d.polygon([(hx, dy - dr), (hx + dr * 1.3, dy), (hx, dy + dr), (hx - dr * 1.3, dy)], outline=STRUCT, width=3)
    d.ellipse([hx - 5, dy - 5, hx + 5, dy + 5], fill=ACCENT)
    fc._arrow(d, hx, hy + r, hx, dy - dr - 4, color=STRUCT)
    # two branches: resolve (left), escalate (right)
    bw, bh = w * 0.34, h * 0.16
    ly = py(0.68)
    lx0, rx0 = px(0.04), px(0.62)
    for bx0 in (lx0, rx0):
        d.rounded_rectangle([bx0, ly, bx0 + bw, ly + bh], radius=8, outline=STRUCT, width=3)
        d.line([(bx0 + bw * 0.14, ly + bh * 0.62), (bx0 + bw * 0.70, ly + bh * 0.62)], fill=FAINT, width=3)
    d.line([(hx - dr * 1.3, dy), (lx0 + bw / 2, dy)], fill=STRUCT, width=2)
    fc._arrow(d, lx0 + bw / 2, dy, lx0 + bw / 2, ly - 4, color=STRUCT)
    d.line([(hx + dr * 1.3, dy), (rx0 + bw / 2, dy)], fill=STRUCT, width=2)
    fc._arrow(d, rx0 + bw / 2, dy, rx0 + bw / 2, ly - 4, color=STRUCT)
    # resolved tick in the left box, escalate arrow in the right
    tx, ty, tr = lx0 + bw * 0.82, ly + bh * 0.45, bh * 0.26
    d.line([(tx - tr, ty), (tx - tr * 0.3, ty + tr * 0.7), (tx + tr, ty - tr * 0.7)], fill=ACCENT, width=3)
    fc._arrow(d, rx0 + bw * 0.84, ly + bh * 0.80, rx0 + bw * 0.84, ly + bh * 0.20, color=ACCENT, w=3)
    # log line: both branches feed the record
    d.line([(lx0 + bw / 2, ly + bh), (lx0 + bw / 2, py(0.96)), (rx0 + bw / 2, py(0.96)), (rx0 + bw / 2, ly + bh)],
           fill=ACCENT, width=2)
    dimension_line(d, x0 - 20, dy - dr, x0 - 20, ly + bh)
    return (x0, y0, x1, y1)


if __name__ == "__main__":
    W, H = 1200, 480
    img = Image.new("RGBA", (W, H), (255, 255, 255, 255))
    d = ImageDraw.Draw(img)
    for i, (label, fn) in enumerate([("A", headset_motif), ("B", chat_motif), ("C", callflow_motif)]):
        cx = int(W * (i + 0.5) / 3)
        d.text((cx - 10, 30), label, font=osw_b(44), fill=INK)
        fn(img, cx, 280, 290, 260)
    out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "out", SLUG)
    os.makedirs(out, exist_ok=True)
    img.convert("RGB").save(os.path.join(out, "_motif-options.png"), "PNG")
    print("saved", os.path.join(out, "_motif-options.png"))

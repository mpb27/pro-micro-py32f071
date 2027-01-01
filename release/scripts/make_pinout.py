#!/usr/bin/env python3
"""Generate the SparkFun-style pinout diagram from the top 3D render.

Draws color-coded pill badges for every pin on J1 (left), J3 (right), and
J2 (bottom), including complete peripheral interfaces verified against
references/py32f071_e_pin_definitions.json:
  - USART1..USART4
  - I2C1, I2C2 (including D25/PB10 SCL)
  - SPI1, SPI2
  - Analog (A0-A3, A6-A7, A10; D8/D9 do NOT have ADC)
  - DAC1 (D18/PA4), DAC2 (D19/PA5)
  - On-board LED and button callouts

Usage:
  python3 make_pinout.py <top_3d.png> <output_pinout.png>
"""

import math
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

# Exact Edge.Cuts bounding box (mm) mapped to opaque green PCB pixels in the
# 1176x1568 shadow-free top render produced by render_3d_no_shadows.py.
MM_X0, MM_X1 = 161.11, 178.89
MM_Y0, MM_Y1 = 78.73, 111.75
PX_X0, PX_X1 = 235.0, 940.0
PX_Y0, PX_Y1 = 129.0, 1439.0

CW, CH = 2900, 2080
OY = 125

FONT_BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
FONT_REG = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"

# Badge (background RGB, foreground RGB) per category / peripheral
COL = {
    "power":   ((20, 20, 20), (255, 255, 255)),
    "arduino": ((34, 211, 238), (15, 23, 42)),
    "port":    ((51, 65, 85), (255, 255, 255)),
    "i2c1":    ((203, 213, 225), (15, 23, 42)),
    "i2c2":    ((100, 116, 139), (255, 255, 255)),
    "analog":  ((74, 222, 128), (15, 23, 42)),
    "dac":     ((20, 184, 166), (255, 255, 255)),
    "usart1":  ((251, 191, 36), (15, 23, 42)),
    "usart2":  ((234, 88, 12), (255, 255, 255)),
    "usart3":  ((161, 98, 7), (255, 255, 255)),
    "usart4":  ((225, 29, 72), (255, 255, 255)),
    "spi1":    ((99, 102, 241), (255, 255, 255)),
    "spi2":    ((192, 132, 252), (15, 23, 42)),
}
LINE_COL = (60, 68, 78)

# Left header (J1 pins 1..12)
LEFT_PINS = [
    [("1", "arduino", 58), ("PA9", "port", 86), ("TX", "usart1", 72), ("SCL", "i2c1", 78), ("SCL", "i2c2", 78)],
    [("0", "arduino", 58), ("PA10", "port", 92), ("RX", "usart1", 72), ("SDA", "i2c1", 78), ("SDA", "i2c2", 78)],
    [("GND", "power", 88)],
    [("GND", "power", 88)],
    [("2", "arduino", 58), ("PB7", "port", 86), ("SDA", "i2c1", 78), ("SDA", "i2c2", 78)],
    [("3", "arduino", 58), ("PB6", "port", 86), ("SCL", "i2c1", 78), ("SCL", "i2c2", 78)],
    [("4", "arduino", 58), ("PB1", "port", 86), ("A6", "analog", 70)],
    [("5", "arduino", 58), ("PB2", "port", 86), ("TX", "usart3", 72)],
    [("6", "arduino", 58), ("PB0", "port", 86), ("A7", "analog", 70), ("RX", "usart3", 72)],
    [("7", "arduino", 58), ("PB5", "port", 86)],
    [("8", "arduino", 58), ("PB8", "port", 86), ("TX", "usart3", 72), ("SCL", "i2c1", 78), ("SCL", "i2c2", 78)],
    [("9", "arduino", 58), ("PB9", "port", 86), ("RX", "usart3", 72), ("SDA", "i2c1", 78), ("SDA", "i2c2", 78)],
]

# Right header (J3 pins 18..29)
RIGHT_PINS = [
    [("5V EXT", "power", 116)],
    [("GND", "power", 88)],
    [("RST", "power", 88), ("PF2", "port", 86)],
    [("5V", "power", 72)],
    [("21", "arduino", 64), ("PA7", "port", 86), ("A3", "analog", 70), ("MOSI", "spi1", 88)],
    [("20", "arduino", 64), ("PA6", "port", 86), ("A2", "analog", 70), ("MISO", "spi1", 88)],
    [("19", "arduino", 64), ("PA5", "port", 86), ("A1", "analog", 70), ("SCK", "spi1", 78), ("DAC2", "dac", 90)],
    [("18", "arduino", 64), ("PA4", "port", 86), ("A0", "analog", 70), ("NSS", "spi1", 78), ("DAC1", "dac", 90), ("TX", "usart2", 72)],
    [("15", "arduino", 64), ("PA0", "port", 86), ("SCLK", "spi2", 88), ("TX", "usart4", 72)],
    [("14", "arduino", 64), ("PA2", "port", 86), ("MISO", "spi2", 88)],
    [("16", "arduino", 64), ("PA1", "port", 86), ("MOSI", "spi2", 88), ("RX", "usart4", 72)],
    [("10", "arduino", 64), ("PA3", "port", 86), ("A10", "analog", 80), ("NSS", "spi2", 78), ("RX", "usart2", 72)],
]

# Bottom header (J2 pins 13..17)
BOT_PINS = [
    [("22", "arduino", 62), ("PC13", "port", 92)],
    [("23", "arduino", 62), ("PC14", "port", 92)],
    [("GND", "power", 88)],
    [("24", "arduino", 62), ("PC15", "port", 92)],
    [("25", "arduino", 62), ("PB10", "port", 92), ("SCL", "i2c1", 76), ("SCL", "i2c2", 76)],
]

LEGEND_ROWS = [
    [("Arduino", "arduino"), ("MCU Port", "port"), ("Power", "power"),
     ("I2C1", "i2c1"), ("I2C2", "i2c2"), ("Analog", "analog"), ("DAC", "dac")],
    [("USART1", "usart1"), ("USART2", "usart2"), ("USART3", "usart3"),
     ("USART4", "usart4"), ("SPI1", "spi1"), ("SPI2", "spi2")],
]


def main() -> int:
    if len(sys.argv) != 3:
        print(f"Usage: {sys.argv[0]} <top_3d.png> <output_pinout.png>", file=sys.stderr)
        return 2

    top_path, out_path = Path(sys.argv[1]), Path(sys.argv[2])
    out_path.parent.mkdir(parents=True, exist_ok=True)

    board = Image.open(top_path).convert("RGBA")
    bw, _ = board.size
    ox = (CW - bw) // 2

    canvas = Image.new("RGBA", (CW, CH), (255, 255, 255, 255))
    canvas.alpha_composite(board, (ox, OY))
    draw = ImageDraw.Draw(canvas)

    f_title = ImageFont.truetype(FONT_BOLD, 44)
    f_sub = ImageFont.truetype(FONT_REG, 22)
    f_pill = ImageFont.truetype(FONT_BOLD, 22)
    f_pill_sm = ImageFont.truetype(FONT_BOLD, 20)
    f_call = ImageFont.truetype(FONT_BOLD, 21)
    f_leg = ImageFont.truetype(FONT_BOLD, 20)

    def mm_to_cv(mx: float, my: float) -> tuple[float, float]:
        bx = PX_X0 + (mx - MM_X0) / (MM_X1 - MM_X0) * (PX_X1 - PX_X0)
        by = PX_Y0 + (my - MM_Y0) / (MM_Y1 - MM_Y0) * (PX_Y1 - PX_Y0)
        return (ox + bx, OY + by)

    def draw_pill(cx, cy, text, kind, min_w=72, h=36, font=f_pill):
        bg, fg = COL[kind]
        bbox = draw.textbbox((0, 0), text, font=font)
        tw, th = bbox[2] - bbox[0], bbox[3] - bbox[1]
        pw = max(min_w, tw + 24)
        draw.rounded_rectangle([cx - pw / 2, cy - h / 2, cx + pw / 2, cy + h / 2], radius=h / 2, fill=bg)
        draw.text((cx - tw / 2 - bbox[0], cy - th / 2 - bbox[1]), text, fill=fg, font=font)

    def draw_dot(x, y, r=4):
        draw.ellipse([x - r, y - r, x + r, y + r], fill=LINE_COL)

    def draw_arrow_halo(p0, p1, col, width=3):
        draw.line([p0, p1], fill=(255, 255, 255), width=width + 4)
        dx, dy = p1[0] - p0[0], p1[1] - p0[1]
        ang = math.atan2(dy, dx)
        L = 15
        a1, a2 = ang + math.pi - 0.45, ang + math.pi + 0.45
        draw.line([p0, p1], fill=col, width=width)
        draw.polygon([
            p1,
            (p1[0] + L * math.cos(a1), p1[1] + L * math.sin(a1)),
            (p1[0] + L * math.cos(a2), p1[1] + L * math.sin(a2)),
        ], fill=col, outline=(255, 255, 255))

    def draw_callout_label(cx, cy, text, outline=(148, 163, 184)):
        bbox = draw.textbbox((0, 0), text, font=f_call)
        tw, th = bbox[2] - bbox[0], bbox[3] - bbox[1]
        px, py = 14, 7
        box = (cx - tw / 2 - px, cy - th / 2 - py, cx + tw / 2 + px, cy + th / 2 + py)
        draw.rounded_rectangle(box, radius=10, fill=(248, 250, 252), outline=outline, width=2)
        draw.text((cx - tw / 2 - bbox[0], cy - th / 2 - bbox[1]), text, fill=(15, 23, 42), font=f_call)
        return box

    def draw_pill_row(start_x, cy, pills, direction=1, gap=12):
        x = start_x
        for label, kind, mw in pills:
            bbox = draw.textbbox((0, 0), label, font=f_pill)
            pw = max(mw, (bbox[2] - bbox[0]) + 24)
            cx = x + direction * (pw / 2)
            draw_pill(cx, cy, label, kind, min_w=mw)
            x += direction * (pw + gap)

    # Title block
    title = "Pro Micro PY32F071 — Pinout (V1)"
    tb = draw.textbbox((0, 0), title, font=f_title)
    draw.text(((CW - (tb[2] - tb[0])) / 2, 24), title, fill=(15, 23, 42), font=f_title)
    sub = "PY32F071C1BT6 (LQFP-48)  •  +5V IO  •  USB-C  •  SWD on Back"
    sb = draw.textbbox((0, 0), sub, font=f_sub)
    draw.text(((CW - (sb[2] - sb[0])) / 2, 82), sub, fill=(71, 85, 105), font=f_sub)

    board_left = ox + PX_X0
    board_right = ox + PX_X1
    board_bot = OY + PX_Y1

    # Left header (J1)
    for i, pills in enumerate(LEFT_PINS):
        px, py = mm_to_cv(162.38, 82.54 + i * 2.54)
        draw.line([(px - 36, py), (120, py)], fill=LINE_COL, width=3)
        draw_dot(px - 36, py)
        draw_pill_row(board_left - 44, py, pills, direction=-1)

    # Right header (J3)
    for i, pills in enumerate(RIGHT_PINS):
        px, py = mm_to_cv(177.62, 82.54 + i * 2.54)
        draw.line([(px + 36, py), (CW - 120, py)], fill=LINE_COL, width=3)
        draw_dot(px + 36, py)
        draw_pill_row(board_right + 44, py, pills, direction=1)

    # Bottom header (J2)
    for i, pills in enumerate(BOT_PINS):
        px, py = mm_to_cv(164.92 + i * 2.54, 110.48)
        x_spread = CW // 2 + (i - 2) * 145
        y_elbow = board_bot + 52
        draw.line([(px, py + 32), (px, y_elbow), (x_spread, y_elbow), (x_spread, y_elbow + 46)], fill=LINE_COL, width=3)
        draw_dot(px, py + 32)
        cy = y_elbow + 76
        for j, (label, kind, mw) in enumerate(pills):
            draw_pill(x_spread, cy + j * 42, label, kind, min_w=mw, h=33, font=f_pill_sm)

    # On-board LED & button callouts
    b_pwr = draw_callout_label(board_left - 245, 175, "PWR LED (Red)", outline=(220, 38, 38))
    draw_arrow_halo((b_pwr[2], (b_pwr[1] + b_pwr[3]) / 2), mm_to_cv(165.2, 92.7), col=(220, 38, 38))

    b_rx = draw_callout_label(board_left - 245, 232, "RX LED (Yellow)", outline=(202, 138, 4))
    draw_arrow_halo((b_rx[2], (b_rx[1] + b_rx[3]) / 2), mm_to_cv(165.2, 102.1), col=(202, 138, 4))

    b_tx = draw_callout_label(board_right + 245, 175, "TX LED (Green)", outline=(22, 163, 74))
    draw_arrow_halo((b_tx[0], (b_tx[1] + b_tx[3]) / 2), mm_to_cv(174.8, 102.1), col=(22, 163, 74))

    draw_callout_label(board_right + 245, 232, "SW1 RESET  •  SW2 BOOT")

    # Legend
    draw.line([(120, CH - 148), (CW - 120, CH - 148)], fill=(203, 213, 225), width=2)
    for r_idx, row in enumerate(LEGEND_ROWS):
        leg_y = CH - 102 + r_idx * 54
        spacing = 178
        lx = (CW - len(row) * spacing) // 2 + spacing // 2
        for label, kind in row:
            draw_pill(lx, leg_y, label, kind, min_w=138, h=38, font=f_leg)
            lx += spacing

    canvas.save(out_path, "PNG")
    print(f"Saved pinout diagram to {out_path} ({canvas.size[0]}x{canvas.size[1]})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

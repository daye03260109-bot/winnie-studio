"""위니 캔버스 PWA 아이콘 생성 (파스텔 팔레트 테마).

512px 기준 좌표로 그린 뒤 4배로 렌더링해 축소(안티에일리어싱).
결과: icon-192.png, icon-512.png, icon-maskable-512.png, apple-touch-icon.png
"""
import math
import os
from PIL import Image, ImageDraw

OUT_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))

BG_FROM = (255, 233, 240, 255)   # #FFE9F0
BG_TO = (243, 234, 255, 255)     # #F3EAFF
CARD = (255, 253, 249, 255)      # #FFFDF9
CARD_EDGE = (255, 204, 218, 255) # #FFCCDA
HOLE = (251, 234, 242, 255)      # #FB EAF2
ACCENT = (255, 133, 161, 255)    # #FF85A1
YELLOW = (255, 214, 70, 255)     # #FFD646
SKY = (186, 230, 253, 255)       # #BAE6FD
MINT = (187, 247, 208, 255)      # #BBF7D0
LILAC = (221, 214, 254, 255)     # #DDD6FE
INK = (139, 127, 154, 255)       # #8B7F9A

S = 4  # 렌더링 배율


def sc(v):
    return int(round(v * S))


def gradient_bg(radius, square=False):
    """대각선 파스텔 그라데이션 + 둥근 모서리."""
    w = 512 * S
    small = Image.new("RGBA", (2, 2))
    small.putpixel((0, 0), BG_FROM)
    small.putpixel((1, 0), tuple(
        int((BG_FROM[i] * 2 + BG_TO[i]) / 3) for i in range(4)))
    small.putpixel((0, 1), tuple(
        int((BG_FROM[i] + BG_TO[i] * 2) / 3) for i in range(4)))
    small.putpixel((1, 1), BG_TO)
    grad = small.resize((w, w), Image.BICUBIC).convert("RGBA")

    if square:
        return grad

    mask = Image.new("L", (w, w), 0)
    md = ImageDraw.Draw(mask)
    md.rounded_rectangle([0, 0, w - 1, w - 1], radius=sc(radius), fill=255)
    grad.putalpha(mask)
    return grad


def palette_layer():
    layer = Image.new("RGBA", (512 * S, 512 * S), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)

    # 붓 — 팔레트 뒤로 들어가는 모양(손잡이만 보이게)
    d.line([(sc(508), sc(508)), (sc(330), sc(330))], fill=INK, width=sc(28))
    d.line([(sc(378), sc(378)), (sc(330), sc(330))], fill=ACCENT, width=sc(32))

    # 팔레트 몸통
    cx, cy, rx, ry = 244, 272, 166, 148
    d.ellipse([sc(cx - rx), sc(cy - ry), sc(cx + rx), sc(cy + ry)],
              fill=CARD, outline=CARD_EDGE, width=sc(9))
    # 엄지 구멍
    d.ellipse([sc(cx + 56), sc(cy + 34), sc(cx + 134), sc(cy + 112)],
              fill=HOLE, outline=CARD_EDGE, width=sc(5))

    # 물감 점 (왼쪽 위 호를 따라)
    dots = [ACCENT, YELLOW, SKY, MINT, LILAC]
    for i, color in enumerate(dots):
        ang = math.radians(100 + i * 34)
        px = cx + 100 * math.cos(ang)
        py = cy - 98 * math.sin(ang)
        r = 25
        d.ellipse([sc(px - r), sc(py - r), sc(px + r), sc(py + r)], fill=color)
    return layer


def star(cx, cy, R, r):
    return [
        (cx, cy - R), (cx + r, cy - r), (cx + R, cy), (cx + r, cy + r),
        (cx, cy + R), (cx - r, cy + r), (cx - R, cy), (cx - r, cy - r)
    ]


def sparkle_layer():
    layer = Image.new("RGBA", (512 * S, 512 * S), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    cx, cy = 384, 134
    # 뒤쪽 파스텔 별 + 앞쪽 흰 별
    d.polygon([(sc(x), sc(y)) for x, y in star(cx + 2, cy + 3, 52, 15)],
              fill=CARD_EDGE)
    d.polygon([(sc(x), sc(y)) for x, y in star(cx, cy, 44, 11)],
              fill=(255, 255, 255, 255))
    return layer


def compose(maskable=False):
    if maskable:
        base = gradient_bg(0, square=True)
    else:
        base = gradient_bg(116)
    base.alpha_composite(palette_layer())
    base.alpha_composite(sparkle_layer())
    return base


def save(img, size, name):
    out = img.resize((size, size), Image.LANCZOS)
    path = os.path.join(OUT_DIR, name)
    out.save(path, "PNG", optimize=True)
    print("saved", path, out.size)


if __name__ == "__main__":
    rounded_icon = compose(maskable=False)
    full_icon = compose(maskable=True)

    save(rounded_icon, 512, "icon-512.png")
    save(rounded_icon, 192, "icon-192.png")
    save(full_icon, 512, "icon-maskable-512.png")
    save(full_icon, 180, "apple-touch-icon.png")

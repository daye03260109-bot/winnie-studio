"""인스타 아카이브 PWA 아이콘 생성 (버터 테마).

512px 기준 좌표로 그린 뒤 4배 크기로 렌더링해 축소(안티에일리어싱).
결과: icon-192.png, icon-512.png, icon-maskable-512.png, apple-touch-icon.png
"""
import os
from PIL import Image, ImageDraw

OUT_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))

BUTTER = (252, 243, 214, 255)      # #FCF3D6
BUTTER_DEEP = (246, 231, 184, 255)  # #F6E7B8
CARD = (255, 253, 247, 255)        # #FFFDF7
BORDER = (234, 219, 168, 255)      # #EADBA8
INK = (59, 47, 35, 255)            # #3B2F23
ACCENT = (226, 125, 84, 255)       # #E27D54
DONE = (59, 150, 114, 255)         # #3B9672
SAND = (224, 203, 143, 255)

S = 4  # 렌더링 배율


def sc(v):
    return int(round(v * S))


def rounded(draw, box, radius, fill=None, outline=None, width=0):
    draw.rounded_rectangle([sc(box[0]), sc(box[1]), sc(box[2]), sc(box[3])],
                           radius=sc(radius), fill=fill, outline=outline,
                           width=sc(width) if width else 0)


def card_layer():
    """앞쪽 사진 카드 (테두리 + 사진 모티프) 레이어."""
    layer = Image.new("RGBA", (512 * S, 512 * S), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    box = (162, 138, 356, 352)
    rounded(d, box, 34, fill=CARD, outline=INK, width=12)
    # 사진 안쪽 여백
    inner = (184, 162, 334, 330)
    rounded(d, inner, 20, fill=(250, 244, 224, 255))

    # 사진 내용(해·산)은 안쪽 프레임에 맞춰 자르기
    content = Image.new("RGBA", layer.size, (0, 0, 0, 0))
    cd = ImageDraw.Draw(content)
    cd.ellipse([sc(198), sc(182), sc(242), sc(226)], fill=ACCENT)
    cd.polygon([(sc(184), sc(334)), (sc(250), sc(236)), (sc(302), sc(316))],
               fill=(214, 190, 132, 255))
    cd.polygon([(sc(244), sc(334)), (sc(288), sc(264)), (sc(336), sc(334))],
               fill=(198, 172, 112, 255))
    mask = Image.new("L", layer.size, 0)
    md = ImageDraw.Draw(mask)
    md.rounded_rectangle([sc(inner[0]), sc(inner[1]), sc(inner[2]), sc(inner[3])],
                         radius=sc(20), fill=255)
    content.putalpha(Image.composite(content.getchannel("A"),
                                     Image.new("L", layer.size, 0), mask))
    layer.alpha_composite(content)
    return layer.rotate(-6, resample=Image.BICUBIC, center=(sc(256), sc(256)))


def back_card_layer():
    layer = Image.new("RGBA", (512 * S, 512 * S), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    rounded(d, (140, 176, 344, 382), 34, fill=BUTTER_DEEP, outline=SAND, width=7)
    return layer.rotate(9, resample=Image.BICUBIC, center=(sc(242), sc(279)))


def badge_layer():
    layer = Image.new("RGBA", (512 * S, 512 * S), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    cx, cy, r = 360, 362, 68
    d.ellipse([sc(cx - r - 9), sc(cy - r - 9), sc(cx + r + 9), sc(cy + r + 9)],
              fill=(255, 253, 247, 255))
    d.ellipse([sc(cx - r), sc(cy - r), sc(cx + r), sc(cy + r)], fill=DONE)
    w = 15
    d.line([(sc(cx - 30), sc(cy + 2)), (sc(cx - 8), sc(cy + 24)),
            (sc(cx + 32), sc(cy - 24))], fill=(255, 255, 255, 255), width=sc(w),
           joint="curve")
    return layer


def compose(maskable=False):
    base = Image.new("RGBA", (512 * S, 512 * S), (0, 0, 0, 0))
    d = ImageDraw.Draw(base)
    if maskable:
        d.rectangle([0, 0, 512 * S, 512 * S], fill=BUTTER)
        rounded(d, (0, 0, 512, 512), 0, fill=BUTTER)
    else:
        rounded(d, (0, 0, 511, 511), 116, fill=BUTTER)
        rounded(d, (3, 3, 508, 508), 114, outline=BORDER, width=3)

    base.alpha_composite(back_card_layer())
    base.alpha_composite(card_layer())
    base.alpha_composite(badge_layer())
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

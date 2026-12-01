#!/usr/bin/env python3
"""찌호 비서실 PWA 아이콘 생성 — 핑크 찌호(ㅈ 눈 + 리본) 192/512."""
import math
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

OUT = "/workspace/downloads/jiho-office-deploy"
FONT = "/usr/share/fonts/pickle-hwp/NotoSansCJKkr-Regular.otf"
S = 2048                          # 4x supersample of 512
BG = (249, 244, 235)              # #f9f4eb
BG_MID = (255, 240, 245)          # 부드러운 핑크 크림
PINK_HI = (255, 230, 239)
PINK = (255, 141, 181)            # #FF8DB5
PINK_DEEP = (232, 108, 148)
BOW = (255, 92, 147)              # #FF5C93
INK = (74, 32, 56)                # #4A2038


def radial_gradient(size, center, inner, outer, power=1.0):
    w, h = size
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    cx, cy = center
    d = np.sqrt((xx - cx) ** 2 + (yy - cy) ** 2)
    d = d / d.max()
    t = np.clip(d ** power, 0, 1)[..., None]
    inner = np.array(inner, dtype=np.float32)
    outer = np.array(outer, dtype=np.float32)
    arr = inner * (1 - t) + outer * t
    return Image.fromarray(arr.astype(np.uint8), "RGB")


def build():
    # 1) 배경: 중앙 크림핑크 → 모서리 웜크림
    bg = radial_gradient((S, S), (S * 0.5, S * 0.46), BG_MID, BG, power=0.85).convert("RGBA")
    img = bg
    d = ImageDraw.Draw(img)

    # 캐릭터 기준: 몸통 44x39 비율
    bw, bh = int(S * 0.545), int(S * 0.480)
    cx, cy = S // 2, int(S * 0.515)
    left, top = cx - bw // 2, cy - bh // 2
    right, bottom = left + bw, top + bh

    # 바닥 그림자
    sh = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    sd = ImageDraw.Draw(sh)
    sd.ellipse([left + bw * 0.16, bottom - bh * 0.02, right - bw * 0.16, bottom + bh * 0.09],
               fill=(158, 116, 88, 62))
    sh = sh.filter(ImageFilter.GaussianBlur(S * 0.011))
    img = Image.alpha_composite(img, sh)
    d = ImageDraw.Draw(img)

    # 귀 (몸통 뒤, 살짝 겹치게)
    ear = int(bw * 0.375)
    for ex in (left + int(bw * 0.02), right - int(bw * 0.02) - ear):
        d.ellipse([ex, top - int(ear * 0.46), ex + ear, top + int(ear * 0.54)], fill=PINK_DEEP + (255,))

    # 몸통 마스크
    mask = Image.new("L", (S, S), 0)
    md = ImageDraw.Draw(mask)
    md.rounded_rectangle([left, top, right, bottom], radius=int(bh * 0.47), fill=255)

    grad = radial_gradient((S, S), (left + bw * 0.33, top + bh * 0.16), PINK_HI, PINK, power=0.9)
    body = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    body.paste(grad, (0, 0), mask)
    img = Image.alpha_composite(img, body)
    d = ImageDraw.Draw(img)

    # 몸통 안쪽 음영/하이라이트 (마스크 안에서만)
    shade = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    sd = ImageDraw.Draw(shade)
    sd.ellipse([left + bw * 0.40, top + bh * 0.52, right + bw * 0.06, bottom + bh * 0.09],
               fill=(198, 76, 116, 72))
    sd.ellipse([left + bw * 0.14, top + bh * 0.01, right - bw * 0.32, top + bh * 0.38],
               fill=(255, 255, 255, 118))
    shade = shade.filter(ImageFilter.GaussianBlur(S * 0.017))
    shade.putalpha(Image.composite(shade.getchannel("A"), Image.new("L", (S, S), 0), mask))
    img = Image.alpha_composite(img, shade)
    d = ImageDraw.Draw(img)

    # 눈: 흰 원 + 굵은 ㅈ
    eye_d = int(bw * 0.30)
    eye_top = top + int(bh * 0.285)
    font = ImageFont.truetype(FONT, int(eye_d * 0.74))
    for ex in (left + int(bw * 0.135), right - int(bw * 0.135) - eye_d):
        esh = Image.new("RGBA", (S, S), (0, 0, 0, 0))
        ed = ImageDraw.Draw(esh)
        ed.ellipse([ex, eye_top + eye_d * 0.07, ex + eye_d, eye_top + eye_d * 1.03], fill=(140, 60, 90, 55))
        esh = esh.filter(ImageFilter.GaussianBlur(S * 0.006))
        img = Image.alpha_composite(img, esh)
        d = ImageDraw.Draw(img)
        d.ellipse([ex, eye_top, ex + eye_d, eye_top + eye_d], fill=(255, 255, 255, 255))
        bb = d.textbbox((0, 0), "ㅈ", font=font, stroke_width=1)
        tw, th = bb[2] - bb[0], bb[3] - bb[1]
        d.text((ex + (eye_d - tw) / 2 - bb[0], eye_top + (eye_d - th) / 2 - bb[1] - eye_d * 0.015),
               "ㅈ", font=font, fill=INK + (255,),
               stroke_width=max(2, int(eye_d * 0.035)), stroke_fill=INK + (255,))

    # 볼
    ch_w, ch_h = int(bw * 0.175), int(bw * 0.115)
    ch_top = bottom - int(bh * 0.295)
    cheek = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    cd = ImageDraw.Draw(cheek)
    for chx in (left + int(bw * 0.055), right - int(bw * 0.055) - ch_w):
        cd.ellipse([chx, ch_top, chx + ch_w, ch_top + ch_h], fill=(255, 116, 148, 135))
    cheek = cheek.filter(ImageFilter.GaussianBlur(S * 0.007))
    cheek.putalpha(Image.composite(cheek.getchannel("A"), Image.new("L", (S, S), 0), mask))
    img = Image.alpha_composite(img, cheek)
    d = ImageDraw.Draw(img)

    # 입
    mw, mh = int(bw * 0.19), int(bh * 0.13)
    mx, my = cx - mw // 2, bottom - int(bh * 0.245)
    lw = max(7, int(S * 0.0062))
    d.arc([mx, my - mh, mx + mw, my + mh], start=12, end=168, fill=INK + (225,), width=lw)
    d.ellipse([mx - lw // 2, my + mh * 0.30, mx + lw // 2, my + mh * 0.30 + lw], fill=INK + (225,))
    d.ellipse([mx + mw - lw // 2, my + mh * 0.30, mx + mw + lw // 2, my + mh * 0.30 + lw], fill=INK + (225,))

    # 리본
    b_cx, b_cy = right - int(bw * 0.10), top + int(bh * 0.03)
    wing_w, wing_h = int(bw * 0.31), int(bh * 0.23)
    for side, ang in ((-1, 22), (1, -22)):
        wimg = Image.new("RGBA", (S, S), (0, 0, 0, 0))
        wd = ImageDraw.Draw(wimg)
        ox = b_cx + side * int(wing_w * 0.40)
        wd.ellipse([ox - wing_w // 2, b_cy - wing_h // 2, ox + wing_w // 2, b_cy + wing_h // 2], fill=BOW + (255,))
        wimg = wimg.rotate(ang, center=(ox, b_cy), resample=Image.BICUBIC)
        img = Image.alpha_composite(img, wimg)
    d = ImageDraw.Draw(img)
    knot = int(wing_w * 0.26)
    d.ellipse([b_cx - knot, b_cy - knot, b_cx + knot, b_cy + knot], fill=BOW + (255,))
    d.ellipse([b_cx - knot * 0.55, b_cy - knot * 0.55, b_cx + knot * 0.55, b_cy + knot * 0.55],
              fill=(255, 214, 228, 255))

    hl = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    hd = ImageDraw.Draw(hl)
    hd.ellipse([b_cx - knot * 0.95, b_cy - knot * 0.95, b_cx - knot * 0.1, b_cy - knot * 0.1],
               fill=(255, 255, 255, 130))
    hl = hl.filter(ImageFilter.GaussianBlur(S * 0.004))
    img = Image.alpha_composite(img, hl)

    for size in (512, 192):
        out = img.resize((size, size), Image.LANCZOS).convert("RGB")
        path = f"{OUT}/icon-{size}.png"
        out.save(path, "PNG", optimize=True)
        print("saved", path, out.size)


if __name__ == "__main__":
    build()

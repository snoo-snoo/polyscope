#!/usr/bin/env python3
"""
Visual-First, Minimal-Text Instagram Stories (1080x1920, 9:16) AND
Instagram Carousel (1080x1350, 4:5) Generator for Hex7 DIY JWST Telescope.

Design philosophy:
- 75%+ full-bleed Blender Cycles studio visuals — NO tiny boxed images!
- Ultra-short, non-nerdy German headlines (max ~6–10 words per slide)
- Zero dense bullet lists, zero heavy engineering jargon
- Smooth cinematic dark vignettes at top & bottom for effortless legibility
- Proper Instagram Story safe zones (top ~190 px, bottom ~210 px)
"""

from __future__ import annotations

import math
import shutil
from dataclasses import dataclass
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

ROOT = Path("/home/michael/code/polyscope")
RENDERS = ROOT / "renders"
OUT_ROOT = ROOT / "social" / "instagram"
CAROUSEL_DIR = OUT_ROOT / "carousel"
STORIES_DIR = OUT_ROOT / "stories"

FONT_DIR = Path("/usr/share/fonts/truetype/noto")
F_EXTRABOLD = str(FONT_DIR / "NotoSans-ExtraBold.ttf")
F_BOLD = str(FONT_DIR / "NotoSans-Bold.ttf")
F_MEDIUM = str(FONT_DIR / "NotoSans-Medium.ttf")

GOLD = (238, 186, 42)
WHITE = (248, 250, 254)
LIGHT = (218, 224, 234)
ORANGE = (240, 102, 20)


def font(path: str, size: int) -> ImageFont.FreeTypeFont:
    return ImageFont.truetype(path, size)


def wrap_text(draw: ImageDraw.ImageDraw, text: str, fnt: ImageFont.FreeTypeFont, max_w: int) -> list[str]:
    words = text.split()
    lines: list[str] = []
    cur = ""
    for w in words:
        cand = f"{cur} {w}".strip()
        if draw.textlength(cand, font=fnt) <= max_w or not cur:
            cur = cand
        else:
            lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def fit_fullbleed(
    img: Image.Image,
    tw: int,
    th: int,
    *,
    zoom: float = 1.0,
    focus_x: float = 0.5,
    focus_y: float = 0.5,
    mode: str = "cover",
) -> Image.Image:
    """Fills (tw, th) edge-to-edge cleanly; `contain_pad` uses sampled studio bg for tall objects."""
    rgb = img.convert("RGB")
    iw, ih = rgb.size
    if mode == "contain_pad":
        edge = rgb.getpixel((10, 10))
        scale = min(tw / iw, (th * 0.78) / ih) * zoom
        nw, nh = int(round(iw * scale)), int(round(ih * scale))
        resized = rgb.resize((nw, nh), Image.Resampling.LANCZOS)
        canvas = Image.new("RGB", (tw, th), edge)
        px = int(round((tw - nw) * focus_x))
        py = int(round((th - nh) * focus_y))
        canvas.paste(resized, (px, py))
        return canvas

    scale = max(tw / iw, th / ih) * zoom
    nw, nh = int(round(iw * scale)), int(round(ih * scale))
    resized = rgb.resize((nw, nh), Image.Resampling.LANCZOS)
    left = int(round(max(0, nw - tw) * focus_x))
    top = int(round(max(0, nh - th) * focus_y))
    return resized.crop((left, top, left + tw, top + th))


def add_cinematic_vignettes(
    img: Image.Image,
    *,
    top_frac: float = 0.36,
    bot_frac: float = 0.34,
    top_alpha: int = 215,
    bot_alpha: int = 225,
) -> Image.Image:
    """Adds silky dark gradient vignettes at top & bottom so minimal text pops over full-bleed photos."""
    w, h = img.size
    alpha = np.zeros((h, w), dtype=np.float32)

    top_h = int(h * top_frac)
    if top_h > 0:
        t = np.linspace(1.0, 0.0, top_h, dtype=np.float32)[:, None] ** 1.45
        alpha[:top_h, :] = np.maximum(alpha[:top_h, :], t * top_alpha)

    bot_h = int(h * bot_frac)
    if bot_h > 0:
        b = np.linspace(0.0, 1.0, bot_h, dtype=np.float32)[:, None] ** 1.45
        alpha[h - bot_h :, :] = np.maximum(alpha[h - bot_h :, :], b * bot_alpha)

    grad = np.zeros((h, w, 4), dtype=np.uint8)
    grad[:, :, 0] = 8
    grad[:, :, 1] = 11
    grad[:, :, 2] = 17
    grad[:, :, 3] = np.clip(alpha, 0, 255).astype(np.uint8)
    return Image.alpha_composite(img.convert("RGBA"), Image.fromarray(grad, mode="RGBA"))


def draw_shadow_text(
    draw: ImageDraw.ImageDraw,
    pos: tuple[float, float],
    text: str,
    fnt: ImageFont.FreeTypeFont,
    fill: tuple[int, int, int],
) -> None:
    x, y = pos
    draw.text((x, y + 3), text, font=fnt, fill=(0, 0, 0, 150))
    draw.text((x, y), text, font=fnt, fill=(*fill, 255))


def draw_footer(canvas: Image.Image, idx: int, total: int, is_story: bool) -> None:
    w, h = canvas.size
    margin = 72
    y = h - (185 if is_story else 72)
    draw = ImageDraw.Draw(canvas)

    dx = margin
    for i in range(1, total + 1):
        if i == idx:
            draw.rounded_rectangle([dx, y + 6, dx + 34, y + 14], radius=4, fill=(*GOLD, 255))
            dx += 44
        else:
            draw.ellipse([dx, y + 6, dx + 8, y + 14], fill=(255, 255, 255, 110))
            dx += 18

    if idx < total:
        label = "TIPPEN" if is_story else "SWIPE"
        f_l = font(F_BOLD, 22)
        lw = draw.textlength(label, font=f_l)
        draw.text((w - margin - lw - 32, y - 2), label, font=f_l, fill=(*GOLD, 255))
        ax = w - margin - 22
        ay = y + 10
        draw.line([(ax, ay), (ax + 18, ay)], fill=(*GOLD, 255), width=3)
        draw.polygon([(ax + 12, ay - 6), (ax + 22, ay), (ax + 12, ay + 6)], fill=(*GOLD, 255))
    else:
        label = "HEX7 · SNOO.AT"
        f_l = font(F_BOLD, 22)
        lw = draw.textlength(label, font=f_l)
        draw.text((w - margin - lw, y - 2), label, font=f_l, fill=(255, 255, 255, 170))


@dataclass
class VisualSlide:
    idx: int
    slug: str
    kicker: str | None
    headline: str
    subline: str
    image_path: Path
    image_path_b: Path | None = None
    fit_mode: str = "cover"       # "cover" | "contain_pad" | "split_v"
    zoom: float = 1.0
    focus_y: float = 0.50
    show_swatches: bool = False
    show_safety: bool = False
    text_position: str = "bottom"  # "top_and_bottom" | "bottom" | "center_cta"


SLIDES: list[VisualSlide] = [
    VisualSlide(
        idx=1,
        slug="01_die_idee",
        kicker="Die Idee:",
        headline="Ein James-Webb-Teleskop aus dem 3D-Drucker.",
        subline="7 Spiegel · 21 Motoren · 100 % DIY",
        image_path=RENDERS / "01_hex7_114_chassis_hero_hero.png",
        zoom=1.08,
        focus_y=0.52,
        text_position="top_and_bottom",
    ),
    VisualSlide(
        idx=2,
        slug="02_wabenmuster",
        kicker=None,
        headline="7 Spiegel im Wabenmuster.",
        subline="Wie das große Vorbild im All – nur fürs eigene Stativ.",
        image_path=RENDERS / "01_hex7_114_chassis_hero_top.png",
        zoom=1.02,
        focus_y=0.50,
    ),
    VisualSlide(
        idx=3,
        slug="03_ganzes_teleskop",
        kicker=None,
        headline="Fast 1 Meter hoch.",
        subline="Carbon-Streben + Kamera direkt vorne im Fokus.",
        image_path=RENDERS / "02_hex7_114_full_telescope_hero.png",
        fit_mode="contain_pad",
        zoom=1.04,
        focus_y=0.46,
    ),
    VisualSlide(
        idx=4,
        slug="04_einzelne_spiegel",
        kicker=None,
        headline="Jeder Spiegel bewegt sich einzeln.",
        subline="21 kleine Motoren richten alle 7 automatisch aus.",
        image_path=RENDERS / "04_hex7_114_mated_exploded_hero.png",
        zoom=1.06,
        focus_y=0.48,
    ),
    VisualSlide(
        idx=5,
        slug="05_fokusring",
        kicker=None,
        headline="Modular in 6 Teilen gedruckt.",
        subline="Passt perfekt aufs Bett vom Snapmaker U1.",
        image_path=RENDERS / "03_hex7_114_focus_spider_detail_hero.png",
        zoom=1.08,
        focus_y=0.48,
    ),
    VisualSlide(
        idx=6,
        slug="06_vier_farben",
        kicker=None,
        headline="4 Farben. Direkt aus einem Druck.",
        subline="Jede Farbe hilft beim Zusammenbau.",
        image_path=RENDERS / "01_hex7_114_chassis_hero_hero.png",
        zoom=1.35,
        focus_y=0.55,
        show_swatches=True,
    ),
    VisualSlide(
        idx=7,
        slug="07_xl_und_goto",
        kicker=None,
        headline="Geht auch in XL + GoTo.",
        subline="Fährt Sterne automatisch per Handy-App an.",
        image_path=RENDERS / "05_hex7_203_chassis_hero_hero.png",
        image_path_b=RENDERS / "06_onstepx_goto_drives_hero_hero.png",
        fit_mode="split_v",
    ),
    VisualSlide(
        idx=8,
        slug="08_nachbauen",
        kicker="Kostenlos nachbauen",
        headline="Alle 3D-Dateien sind live.",
        subline="Snapmaker Space · Printables · Thingiverse · Blog auf snoo.at",
        image_path=RENDERS / "01_hex7_114_chassis_hero_hero.png",
        zoom=1.12,
        focus_y=0.50,
        show_safety=True,
        text_position="center_cta",
    ),
]


def render_visual_slide(sp: VisualSlide, is_story: bool) -> Image.Image:
    w, h = (1080, 1920) if is_story else (1080, 1350)
    margin = 72
    cw = w - 2 * margin

    # 1. Full-bleed background visual
    if sp.fit_mode == "split_v" and sp.image_path_b is not None:
        gap = 10
        h_top = (h - gap) // 2
        h_bot = h - gap - h_top
        img_a = fit_fullbleed(Image.open(sp.image_path), w, h_top, zoom=1.08, focus_y=0.52)
        img_b = fit_fullbleed(Image.open(sp.image_path_b), w, h_bot, zoom=1.06, focus_y=0.44)
        bg = Image.new("RGB", (w, h), (10, 13, 19))
        bg.paste(img_a, (0, 0))
        bg.paste(img_b, (0, h_top + gap))
    else:
        bg = fit_fullbleed(
            Image.open(sp.image_path),
            w,
            h,
            zoom=sp.zoom,
            focus_y=sp.focus_y,
            mode=sp.fit_mode,
        )

    # 2. Vignettes (lighter on pure image slides so the render stays bright & crisp!)
    if sp.text_position == "top_and_bottom":
        canvas = add_cinematic_vignettes(bg, top_frac=0.38, bot_frac=0.25, top_alpha=225, bot_alpha=215)
    elif sp.text_position == "center_cta":
        canvas = add_cinematic_vignettes(bg, top_frac=0.52, bot_frac=0.52, top_alpha=220, bot_alpha=235)
    else:
        canvas = add_cinematic_vignettes(bg, top_frac=0.16, bot_frac=0.38, top_alpha=110, bot_alpha=235)

    draw = ImageDraw.Draw(canvas)

    # Subtle top tag pill on Slide 1 only (keeps slides 2-7 super clean & uncluttered!)
    top_safe = 210 if is_story else 76
    bot_safe = h - (245 if is_story else 128)

    if sp.text_position == "top_and_bottom":
        y = top_safe
        if sp.kicker:
            f_k = font(F_EXTRABOLD, 92 if is_story else 78)
            kb = draw.textbbox((0, 0), sp.kicker, font=f_k)
            draw_shadow_text(draw, (margin, y - kb[1]), sp.kicker, f_k, GOLD)
            y += (kb[3] - kb[1]) + (24 if is_story else 18)

        f_hl = font(F_EXTRABOLD, 56 if is_story else 48)
        for ln in wrap_text(draw, sp.headline, f_hl, cw):
            draw_shadow_text(draw, (margin, y), ln, f_hl, WHITE)
            y += int((56 if is_story else 48) * 1.18)

        # Short subline pill neatly at bottom
        f_sub = font(F_BOLD, 30 if is_story else 26)
        sb = draw.textbbox((0, 0), sp.subline, font=f_sub)
        sh = sb[3] - sb[1]
        draw_shadow_text(draw, (margin, bot_safe - sh - 10), sp.subline, f_sub, LIGHT)

    elif sp.text_position == "center_cta":
        y = top_safe + (40 if is_story else 10)
        if sp.kicker:
            f_k = font(F_EXTRABOLD, 72 if is_story else 60)
            kb = draw.textbbox((0, 0), sp.kicker, font=f_k)
            draw_shadow_text(draw, (margin, y - kb[1]), sp.kicker, f_k, GOLD)
            y += (kb[3] - kb[1]) + 22
        f_hl = font(F_EXTRABOLD, 56 if is_story else 48)
        for ln in wrap_text(draw, sp.headline, f_hl, cw):
            draw_shadow_text(draw, (margin, y), ln, f_hl, WHITE)
            y += int((56 if is_story else 48) * 1.18)

        # Bottom CTA details + compact safety note
        by = bot_safe
        if sp.show_safety:
            f_w = font(F_MEDIUM, 24 if is_story else 21)
            w_txt = "Hinweis: Niemals ohne Filter auf die Sonne richten."
            wb = draw.textbbox((0, 0), w_txt, font=f_w)
            by -= (wb[3] - wb[1]) + 22
            draw_shadow_text(draw, (margin, by), w_txt, f_w, (255, 195, 145))

        f_sub = font(F_BOLD, 32 if is_story else 28)
        slines = wrap_text(draw, sp.subline, f_sub, cw)
        step = 42 if is_story else 36
        by -= len(slines) * step + 18
        for sl in slines:
            draw_shadow_text(draw, (margin, by), sl, f_sub, WHITE)
            by += step

    else:
        # Clean minimal bottom overlay — lets 75% of the photo breathe completely unobstructed!
        by = bot_safe

        if sp.show_swatches:
            # Sleek 4-dot single-row bar at bottom
            sw = [
                ("Schwarz", (24, 26, 30)),
                ("Gold", (212, 160, 23)),
                ("Silber", (168, 176, 186)),
                ("Orange", (232, 93, 4)),
            ]
            bar_h = 64
            by -= bar_h + 22
            ov = Image.new("RGBA", canvas.size, (0, 0, 0, 0))
            od = ImageDraw.Draw(ov)
            od.rounded_rectangle([margin, by, w - margin, by + bar_h], radius=32, fill=(14, 18, 26, 200), outline=(255, 255, 255, 45), width=2)
            cell_w = cw / 4.0
            f_sw = font(F_BOLD, 24 if is_story else 22)
            for i, (nm, rgb) in enumerate(sw):
                cx = int(margin + i * cell_w + 26)
                cy = by + bar_h // 2
                od.ellipse([cx, cy - 13, cx + 26, cy + 13], fill=(*rgb, 255), outline=(255, 255, 255, 140), width=2)
                od.text((cx + 36, cy - 14), nm, font=f_sw, fill=(*WHITE, 255))
            canvas.alpha_composite(ov)
            draw = ImageDraw.Draw(canvas)

        # Subline
        f_sub = font(F_MEDIUM, 32 if is_story else 27)
        slines = wrap_text(draw, sp.subline, f_sub, cw)
        sub_step = 42 if is_story else 35
        by -= len(slines) * sub_step + 14
        sy = by
        for sl in slines:
            draw_shadow_text(draw, (margin, sy), sl, f_sub, LIGHT)
            sy += sub_step

        # Bold Headline right above subline
        hl_sz = 58 if is_story else 50
        f_hl = font(F_EXTRABOLD, hl_sz)
        hlines = wrap_text(draw, sp.headline, f_hl, cw)
        hl_step = int(hl_sz * 1.15)
        by -= len(hlines) * hl_step + 10
        hy = by
        for hl in hlines:
            draw_shadow_text(draw, (margin, hy), hl, f_hl, WHITE)
            hy += hl_step

    draw_footer(canvas, sp.idx, len(SLIDES), is_story=is_story)
    return canvas.convert("RGB")


def build_contact_sheet(paths: list[Path], out_path: Path, thumb_w: int = 320) -> None:
    imgs = [Image.open(p) for p in paths]
    ratio = imgs[0].height / imgs[0].width
    thumb_h = int(round(thumb_w * ratio))
    cols = 4
    rows = math.ceil(len(imgs) / cols)
    pad = 14
    sheet = Image.new("RGB", (cols * thumb_w + (cols + 1) * pad, rows * thumb_h + (rows + 1) * pad), (12, 15, 22))
    for i, im in enumerate(imgs):
        r, c = divmod(i, cols)
        sheet.paste(im.resize((thumb_w, thumb_h), Image.Resampling.LANCZOS), (pad + c * (thumb_w + pad), pad + r * (thumb_h + pad)))
    sheet.save(out_path, optimize=True)


def main() -> None:
    for d in (CAROUSEL_DIR, STORIES_DIR):
        if d.exists():
            shutil.rmtree(d)
        d.mkdir(parents=True, exist_ok=True)

    c_paths: list[Path] = []
    s_paths: list[Path] = []
    for sp in SLIDES:
        c_out = CAROUSEL_DIR / f"{sp.slug}_carousel_4x5.jpg"
        render_visual_slide(sp, is_story=False).save(c_out, format="JPEG", quality=93, optimize=True)
        c_paths.append(c_out)

        s_out = STORIES_DIR / f"{sp.slug}_story_9x16.jpg"
        render_visual_slide(sp, is_story=True).save(s_out, format="JPEG", quality=93, optimize=True)
        s_paths.append(s_out)

    build_contact_sheet(c_paths, OUT_ROOT / "_preview_carousel_sheet.png", thumb_w=320)
    build_contact_sheet(s_paths, OUT_ROOT / "_preview_stories_sheet.png", thumb_w=260)
    print(f"Generated {len(c_paths)} visual-first Carousel + {len(s_paths)} Story JPEGs!")


if __name__ == "__main__":
    main()

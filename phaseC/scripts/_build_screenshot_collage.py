#!/usr/bin/env python3
"""Build AI-LEO screenshot collage PNGs for Phase C9.4 (Pillow). Non-simulator."""

from __future__ import annotations

from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

REPO_ROOT = Path(__file__).resolve().parents[2]
SCREENSHOTS = REPO_ROOT / "phaseC/public_release/website_static/assets/screenshots"

PANELS: list[tuple[str, str]] = [
    ("homepage_ai_leo_policy.png", "Homepage / 10-second workflow"),
    ("orbit_visualization_1000sat_3D.png", "1000-satellite orbit visualization"),
    ("conjunction_candidates_1000sat.png", "Conjunction-screening candidates"),
    ("policy_comparison_1000sat.png", "R0/R1/R2 policy comparison"),
    ("ai_triage_1000sat.png", "AI triage"),
    ("evidence_pack.png", "Evidence pack"),
]

BG = (10, 22, 40)  # #0a1628
ACCENT = (34, 211, 238)  # #22d3ee
SUBTEXT = (148, 163, 184)
TITLE_TEXT = (241, 245, 249)

TITLE = "AI-LEO Policy Simulator"
SUBTITLE = "SGP4 + Governance Regimes + Bounded AI Triage"


def _load_font(size: int) -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
    for path in (
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
        "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",
    ):
        p = Path(path)
        if p.exists():
            return ImageFont.truetype(str(p), size=size)
    return ImageFont.load_default()


def _text_size(draw: ImageDraw.ImageDraw, text: str, font: ImageFont.ImageFont) -> tuple[int, int]:
    bbox = draw.textbbox((0, 0), text, font=font)
    return bbox[2] - bbox[0], bbox[3] - bbox[1]


def build_collage(canvas_width: int) -> Image.Image:
    mx = 40
    my_top = 28
    gutter = 32
    border_w = 2
    inner_pad = 12

    label_font_size = 22 if canvas_width <= 2200 else 28
    title_font_size = 34 if canvas_width <= 2200 else 50
    subtitle_font_size = 17 if canvas_width <= 2200 else 24

    slot_w = int((canvas_width - 2 * mx - 2 * gutter) / 3)
    max_thumb_w = slot_w - inner_pad - 2 * border_w

    thumbs: list[Image.Image] = []
    for fname, _lbl in PANELS:
        path = SCREENSHOTS / fname
        if not path.exists():
            raise FileNotFoundError(path)
        im = Image.open(path).convert("RGBA")
        im.thumbnail((max_thumb_w, 9000), Image.Resampling.LANCZOS)
        thumbs.append(im)

    label_font = _load_font(label_font_size)
    title_font = _load_font(title_font_size)
    subtitle_font = _load_font(subtitle_font_size)

    img_probe = Image.new("RGB", (10, 10), BG)
    draw_probe = ImageDraw.Draw(img_probe)
    label_h = label_font_size + 14

    row_panel_h: list[int] = []
    for row in range(2):
        chunk = thumbs[row * 3 : row * 3 + 3]
        mh = max(t.height for t in chunk)
        row_panel_h.append(mh + inner_pad + 2 * border_w)

    header_probe = Image.new("RGB", (canvas_width, 200), BG)
    dh = ImageDraw.Draw(header_probe)
    tw, th = _text_size(dh, TITLE, title_font)
    sw, sh = _text_size(dh, SUBTITLE, subtitle_font)
    header_h = th + sh + 36

    canvas_h = my_top + header_h + row_panel_h[0] + label_h + gutter + row_panel_h[1] + label_h + 48

    out = Image.new("RGB", (canvas_width, canvas_h), BG)
    draw = ImageDraw.Draw(out)

    tw, th = _text_size(draw, TITLE, title_font)
    draw.text(((canvas_width - tw) / 2, my_top), TITLE, fill=ACCENT, font=title_font)
    sw, sh = _text_size(draw, SUBTITLE, subtitle_font)
    draw.text(((canvas_width - sw) / 2, my_top + th + 10), SUBTITLE, fill=SUBTEXT, font=subtitle_font)

    y_blocks = my_top + header_h

    idx = 0
    for row in range(2):
        row_y = y_blocks if row == 0 else y_blocks + label_h + row_panel_h[0] + gutter
        box_inner_h = row_panel_h[row] - 2 * border_w
        x = mx
        for _col in range(3):
            _fname, label = PANELS[idx]
            thumb = thumbs[idx]

            lw, _lh = _text_size(draw, label, label_font)
            draw.text((x + (slot_w - lw) / 2, row_y), label, fill=TITLE_TEXT, font=label_font)

            cell_y = row_y + label_h
            bx0, by0 = x, cell_y
            bx1 = x + slot_w - 1
            by1 = cell_y + row_panel_h[row] - 1
            draw.rectangle([bx0, by0, bx1, by1], outline=ACCENT, width=border_w)

            inner_x0 = bx0 + border_w + (slot_w - 2 * border_w - thumb.width) // 2
            inner_y0 = by0 + border_w + (box_inner_h - thumb.height) // 2
            if thumb.mode == "RGBA":
                out.paste(thumb, (inner_x0, inner_y0), thumb.split()[3])
            else:
                out.paste(thumb, (inner_x0, inner_y0))

            x += slot_w + gutter
            idx += 1

    return out


def main() -> None:
    small = build_collage(2000)
    small_path = SCREENSHOTS / "ai_leo_screenshot_collage.png"
    small.save(small_path, format="PNG", optimize=True)
    print(f"Wrote {small_path} size={small.size}")

    large = build_collage(4000)
    large_path = SCREENSHOTS / "ai_leo_screenshot_collage_large.png"
    large.save(large_path, format="PNG", optimize=False)
    print(f"Wrote {large_path} size={large.size}")


if __name__ == "__main__":
    main()

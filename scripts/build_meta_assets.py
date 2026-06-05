#!/usr/bin/env python3
"""Build favicon.png, apple-touch-icon.png, and og-image.png from primitives.
Plus robots.txt and sitemap.xml.
"""
from __future__ import annotations

from datetime import date
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

SITE = Path("/media/mikeeshattuk/AI_STORE/Satya Jaganathan - 10 a Day Ads System/build/site")

BG = (11, 14, 18)        # Counsel --bg
HL = (200, 157, 79)      # Counsel --accent (brass)
TEXT = (238, 240, 245)   # Counsel --text
MUTED = (139, 147, 165)  # Counsel --text-muted
CARD_BG = (20, 24, 33)   # Counsel --bg-elev


def _font(size: int) -> ImageFont.ImageFont:
    # Try a sensible bold font; fall back to default if unavailable.
    for cand in (
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
        "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",
        "/usr/share/fonts/TTF/DejaVuSans-Bold.ttf",
    ):
        p = Path(cand)
        if p.exists():
            return ImageFont.truetype(str(p), size)
    return ImageFont.load_default()


def _font_regular(size: int) -> ImageFont.ImageFont:
    for cand in (
        "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
        "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf",
    ):
        p = Path(cand)
        if p.exists():
            return ImageFont.truetype(str(p), size)
    return ImageFont.load_default()


def build_favicon_png(path: Path, size: int) -> None:
    img = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    radius = int(size * 0.18)
    d.rounded_rectangle((0, 0, size - 1, size - 1), radius=radius, fill=BG)
    f = _font(int(size * 0.55))
    text = "10"
    bbox = d.textbbox((0, 0), text, font=f)
    tw = bbox[2] - bbox[0]
    th = bbox[3] - bbox[1]
    d.text(((size - tw) / 2 - bbox[0], (size - th) / 2 - bbox[1] - size * 0.04),
           text, font=f, fill=HL)
    img.save(path, format="PNG", optimize=True)


def build_og_image(path: Path) -> None:
    W, H = 1200, 630
    img = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(img)
    # Accent stripe along left edge
    d.rectangle((0, 0, 8, H), fill=HL)
    # Logo mark (rounded square + 10) top-left
    mark_size = 80
    pad = 64
    mark = Image.new("RGBA", (mark_size, mark_size), (0, 0, 0, 0))
    md = ImageDraw.Draw(mark)
    md.rounded_rectangle((0, 0, mark_size - 1, mark_size - 1),
                         radius=int(mark_size * 0.18), fill=CARD_BG)
    fm = _font(int(mark_size * 0.55))
    bb = md.textbbox((0, 0), "10", font=fm)
    md.text(((mark_size - (bb[2] - bb[0])) / 2 - bb[0],
             (mark_size - (bb[3] - bb[1])) / 2 - bb[1] - mark_size * 0.04),
            "10", font=fm, fill=HL)
    img.paste(mark, (pad, pad), mark)
    # Wordmark next to logo
    fw = _font(32)
    d.text((pad + mark_size + 18, pad + 22), "10dayads.mikee.ai",
           font=fw, fill=TEXT)
    # Headline
    fh = _font(76)
    headline = "A free AI agent that"
    headline2 = "runs your freelancer"
    headline3 = "ad system."
    y = 220
    for line in (headline, headline2, headline3):
        d.text((pad, y), line, font=fh, fill=TEXT)
        y += 90
    # Tagline
    ft = _font_regular(28)
    d.text((pad, 510), "Free download. Free course. No upsell.",
           font=ft, fill=MUTED)
    # Bottom-right CTA chip
    chip_text = "10dayads.mikee.ai →"
    fc = _font(24)
    cb = d.textbbox((0, 0), chip_text, font=fc)
    cw, ch = cb[2] - cb[0], cb[3] - cb[1]
    chip_pad_x, chip_pad_y = 22, 14
    chip_x1 = W - pad - cw - chip_pad_x * 2
    chip_y1 = H - pad - ch - chip_pad_y * 2
    d.rounded_rectangle(
        (chip_x1, chip_y1, W - pad, H - pad),
        radius=12, fill=HL,
    )
    d.text((chip_x1 + chip_pad_x - cb[0], chip_y1 + chip_pad_y - cb[1]),
           chip_text, font=fc, fill=(26, 14, 2))
    img.save(path, format="PNG", optimize=True)


def build_robots(path: Path) -> None:
    path.write_text(
        "User-agent: *\n"
        "Allow: /\n"
        "Disallow: /downloads/\n"
        "\n"
        "Sitemap: https://10dayads.mikee.ai/sitemap.xml\n",
        encoding="utf-8",
    )


def build_sitemap(path: Path) -> None:
    today = date.today().isoformat()
    urls: list[tuple[str, str, float]] = [
        ("/", today, 1.0),
        ("/course/01-the-thesis/", today, 0.8),
        ("/course/02-find-your-niche/", today, 0.8),
        ("/course/03-build-the-package/", today, 0.8),
        ("/course/04-price-it/", today, 0.8),
        ("/course/05-five-profit-levers/", today, 0.8),
        ("/course/06-write-the-ads/", today, 0.8),
        ("/course/07-launch-the-campaign/", today, 0.8),
        ("/course/08-qualify-leads/", today, 0.8),
        ("/course/09-read-the-numbers/", today, 0.8),
        ("/course/10-the-system/", today, 0.8),
        ("/support/troubleshooting-flowchart.html", today, 0.6),
        ("/support/whatsapp-6-step-card.html", today, 0.6),
        ("/support/policy-lint-checklist.html", today, 0.6),
        ("/support/prompt-packs.html", today, 0.6),
        ("/support/dashboard-templates.html", today, 0.6),
        ("/support/pricing-calculator.html", today, 0.6),
    ]
    out: list[str] = [
        '<?xml version="1.0" encoding="UTF-8"?>',
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">',
    ]
    for loc, mod, prio in urls:
        out.append("  <url>")
        out.append(f"    <loc>https://10dayads.mikee.ai{loc}</loc>")
        out.append(f"    <lastmod>{mod}</lastmod>")
        out.append(f"    <priority>{prio:.1f}</priority>")
        out.append("  </url>")
    out.append("</urlset>\n")
    path.write_text("\n".join(out), encoding="utf-8")


def main() -> None:
    build_favicon_png(SITE / "favicon-32.png", 32)
    print("  -> favicon-32.png")
    build_favicon_png(SITE / "favicon-180.png", 180)
    print("  -> favicon-180.png (apple-touch)")
    build_favicon_png(SITE / "favicon-512.png", 512)
    print("  -> favicon-512.png")
    build_og_image(SITE / "og-image.png")
    print("  -> og-image.png (1200x630)")
    build_robots(SITE / "robots.txt")
    print("  -> robots.txt")
    build_sitemap(SITE / "sitemap.xml")
    print("  -> sitemap.xml")


if __name__ == "__main__":
    main()

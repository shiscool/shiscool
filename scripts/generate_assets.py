#!/usr/bin/env python3
"""
Generate minimalist light-theme SVG assets for shiscool's GitHub Profile:
  1. assets/hero.svg
     Clean editorial header with subtle SPAD single-photon & DVS event motifs.
  2. assets/gallery.svg
     Pure, text-free infinite horizontal-sliding image carousel built from
     all images inside assets/gallery/.

To add, remove, or replace images in the sliding gallery:
  Place images (.jpg/.jpeg/.png/.webp/.gif) inside assets/gallery/ (prefix with
  01_, 02_, ... to control order) and run this script — or simply upload them
  directly on GitHub, where GitHub Actions rebuilds assets/gallery.svg automatically.
"""

from __future__ import annotations

import base64
import hashlib
import io
import math
import re
from html import escape
from pathlib import Path

from PIL import Image, ImageOps

ROOT = Path(__file__).resolve().parent.parent
ASSETS_DIR = ROOT / "assets"
GALLERY_SRC_DIR = ASSETS_DIR / "gallery"
HERO_PHOTO_PATH = ASSETS_DIR / "hero-photo.jpg"
README_PATH = ROOT / "README.md"

SUPPORTED_EXTS = {".jpg", ".jpeg", ".png", ".webp", ".gif"}

THEME = {
    "surface": "#F8FAFC",
    "card_bg": "#FFFFFF",
    "border": "#E2E8F0",
    "card_border": "#E2E8F0",
    "text_primary": "#0F172A",
    "text_secondary": "#475569",
    "text_muted": "#94A3B8",
    "accent": "#0284C7",
    "accent_alt": "#6366F1",
    "pill_bg": "#F1F5F9",
    "pill_border": "#DCE4EE",
    "pill_text": "#334155",
    "grid_dot": "#CBD5E1",
    "glow_a": "#38BDF8",
    "glow_b": "#818CF8",
    "glow_opacity": "0.10",
    "wave_opacity": "0.38",
}


def encode_hero_photo(path: Path, target_w: int = 500, target_h: int = 278) -> str:
    """Fit hero landscape photo cleanly and encode to crisp base64 JPEG."""
    with Image.open(path) as img:
        img = ImageOps.exif_transpose(img).convert("RGB")
        fitted = ImageOps.fit(
            img,
            (target_w, target_h),
            method=Image.Resampling.LANCZOS,
            centering=(0.5, 0.52),
        )
        buf = io.BytesIO()
        fitted.save(buf, format="JPEG", quality=88, optimize=True)
        b64 = base64.b64encode(buf.getvalue()).decode("ascii")
        return f"data:image/jpeg;base64,{b64}"


def build_hero_svg() -> str:
    t = THEME
    w, h = 880, 184

    # Subtle dot matrix accent behind the right photo card
    grid_dots: list[str] = []
    for gx in range(520, 860, 22):
        for gy in range(22, 166, 22):
            dist = math.hypot(gx - 716, gy - 92)
            op = max(0.03, 0.26 - dist / 430.0)
            grid_dots.append(
                f'<circle cx="{gx}" cy="{gy}" r="1.1" fill="{t["grid_dot"]}" opacity="{op:.2f}"/>'
            )

    # Subtle ambient photon accents beside the photo card
    events = [
        (548, 46, t["accent"], 0.0, 4.8),
        (560, 140, t["accent_alt"], 1.5, 5.4),
    ]
    event_nodes: list[str] = []
    for cx, cy, color, begin, dur in events:
        event_nodes.append(
            f"""    <g transform="translate({cx}, {cy})">
      <circle cx="0" cy="0" r="2.1" fill="{color}" class="pulse-dot" style="animation-duration:{dur}s;animation-delay:{begin}s"/>
      <circle cx="0" cy="0" r="3.6" fill="none" stroke="{color}" stroke-width="1" class="pulse-ring" style="animation-duration:{dur}s;animation-delay:{begin}s"/>
    </g>"""
        )

    # Framed 16:9 landscape photo card on the right side
    fx, fy, fw, fh = 582, 18, 262, 148
    pad = 6
    px, py, pw, ph = fx + pad, fy + pad, fw - pad * 2, fh - pad * 2
    photo_block = ""
    photo_def = ""
    if HERO_PHOTO_PATH.exists():
        photo_uri = encode_hero_photo(HERO_PHOTO_PATH, target_w=pw * 2, target_h=ph * 2)
        photo_def = (
            f'    <clipPath id="heroPhotoClip">\n'
            f'      <rect x="{px}" y="{py}" width="{pw}" height="{ph}" rx="10"/>\n'
            f'    </clipPath>\n'
            f'    <filter id="cardShadow" x="-15%" y="-20%" width="130%" height="150%">\n'
            f'      <feDropShadow dx="0" dy="6" stdDeviation="10" flood-color="#0F172A" flood-opacity="0.10"/>\n'
            f'    </filter>'
        )
        photo_block = f"""    <!-- Framed Landscape Hero Photo -->
    <g>
      <rect x="{fx}" y="{fy}" width="{fw}" height="{fh}" rx="14" fill="#FFFFFF" stroke="{t['border']}" stroke-width="1" filter="url(#cardShadow)"/>
      <image x="{px}" y="{py}" width="{pw}" height="{ph}"
             clip-path="url(#heroPhotoClip)" preserveAspectRatio="xMidYMid slice"
             href="{photo_uri}" xlink:href="{photo_uri}"/>
      <rect x="{px + 0.5}" y="{py + 0.5}" width="{pw - 1}" height="{ph - 1}" rx="10" fill="none" stroke="#0F172A" stroke-opacity="0.08" stroke-width="0.75"/>
    </g>"""

    return f"""<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="shiscool profile banner">
  <style>
    @keyframes photonDot {{
      0%, 100% {{ opacity: 0.18; }}
      18% {{ opacity: 0.85; }}
      55% {{ opacity: 0.22; }}
    }}
    @keyframes photonRing {{
      0% {{ transform: scale(0.6); opacity: 0; }}
      15% {{ opacity: 0.5; }}
      60% {{ transform: scale(3.0); opacity: 0; }}
      100% {{ transform: scale(3.0); opacity: 0; }}
    }}
    .pulse-dot {{ animation: photonDot 4.8s ease-in-out infinite; }}
    .pulse-ring {{ transform-box: fill-box; transform-origin: center; animation: photonRing 4.8s ease-out infinite; }}
  </style>
  <defs>
    <radialGradient id="heroGlowA" cx="82%" cy="35%" r="40%">
      <stop offset="0%" stop-color="{t['glow_a']}" stop-opacity="{t['glow_opacity']}"/>
      <stop offset="100%" stop-color="{t['glow_a']}" stop-opacity="0"/>
    </radialGradient>
    <radialGradient id="heroGlowB" cx="68%" cy="85%" r="34%">
      <stop offset="0%" stop-color="{t['glow_b']}" stop-opacity="{t['glow_opacity']}"/>
      <stop offset="100%" stop-color="{t['glow_b']}" stop-opacity="0"/>
    </radialGradient>
    <clipPath id="heroClip">
      <rect x="1" y="1" width="{w - 2}" height="{h - 2}" rx="16"/>
    </clipPath>
{photo_def}
  </defs>

  <g clip-path="url(#heroClip)">
    <rect x="0" y="0" width="{w}" height="{h}" fill="{t['surface']}"/>
    <rect x="0" y="0" width="{w}" height="{h}" fill="url(#heroGlowA)"/>
    <rect x="0" y="0" width="{w}" height="{h}" fill="url(#heroGlowB)"/>

    <g>
      {''.join(grid_dots)}
    </g>

{chr(10).join(event_nodes)}

{photo_block}

    <!-- Clean Left Typography (vertically centered) -->
    <g>
      <text x="48" y="84" font-family="-apple-system,BlinkMacSystemFont,'Segoe UI','Inter',Helvetica,Arial,sans-serif" font-size="46" font-weight="600" letter-spacing="-1.2" fill="{t['text_primary']}">shiscool<tspan fill="{t['accent']}">.</tspan></text>

      <text x="49" y="114" font-family="-apple-system,BlinkMacSystemFont,'Segoe UI','Inter',Helvetica,Arial,sans-serif" font-size="14" font-weight="400" fill="{t['text_secondary']}">PhD · Single-Photon Imaging &amp; Neuromorphic Vision</text>
      <text x="49" y="138" font-family="'PingFang SC','Hiragino Sans GB','Microsoft YaHei',-apple-system,sans-serif" font-size="13" font-weight="400" fill="{t['text_muted']}">SPAD · 图像降噪 · DVS</text>
    </g>
  </g>

  <rect x="0.5" y="0.5" width="{w - 1}" height="{h - 1}" rx="16" fill="none" stroke="{t['border']}" stroke-width="1"/>
</svg>
"""


def encode_gallery_image(path: Path, target_w: int = 384, target_h: int = 384) -> str:
    """Preserve GIF animation and center-crop still images as JPEG."""
    if path.suffix.lower() == ".gif":
        b64 = base64.b64encode(path.read_bytes()).decode("ascii")
        return f"data:image/gif;base64,{b64}"

    with Image.open(path) as img:
        img = ImageOps.exif_transpose(img).convert("RGB")
        iw, ih = img.size
        mx, my = int(iw * 0.03), int(ih * 0.03)
        if iw > 2 * mx + 20 and ih > 2 * my + 20:
            img = img.crop((mx, my, iw - mx, ih - my))
        fitted = ImageOps.fit(
            img,
            (target_w, target_h),
            method=Image.Resampling.LANCZOS,
            centering=(0.5, 0.45),
        )
        buf = io.BytesIO()
        fitted.save(buf, format="JPEG", quality=82, optimize=True, progressive=False)
        b64 = base64.b64encode(buf.getvalue()).decode("ascii")
        return f"data:image/jpeg;base64,{b64}"


def build_gallery_svg(image_paths: list[Path]) -> str:
    t = THEME
    w = 880
    card_w = 196
    card_h = 196
    img_pad = 6
    img_w = card_w - img_pad * 2
    img_h = card_h - img_pad * 2
    gap = 18
    step = card_w + gap
    pad_y = 20
    h = card_h + pad_y * 2

    items = list(image_paths)
    if not items:
        raise ValueError(f"No images found in {GALLERY_SRC_DIR}")

    # Encode each unique image ONCE inside <defs>
    encoded_map: dict[Path, str] = {}
    defs_images: list[str] = []
    for idx, p in enumerate(items, 1):
        img_id = f"art-{idx}"
        data_uri = encode_gallery_image(p, target_w=img_w * 2, target_h=img_h * 2)
        encoded_map[p] = img_id
        defs_images.append(
            f'    <image id="{img_id}" width="{img_w}" height="{img_h}" '
            f'preserveAspectRatio="xMidYMid slice" href="{data_uri}" xlink:href="{data_uri}"/>'
        )

    # Repeat base sequence enough times so one seamless cycle covers the full viewport
    base_cycle = list(items)
    while len(base_cycle) * step < w + step:
        base_cycle.extend(items)

    cycle_width = len(base_cycle) * step
    duration_sec = max(14.0, round(cycle_width / 40.0, 1))

    # Build two back-to-back cycles for seamless infinite sliding
    start_x = 24
    cards_svg: list[str] = []
    for copy_idx in range(2):
        for pos, p in enumerate(base_cycle):
            img_id = encoded_map[p]
            cx = start_x + copy_idx * cycle_width + pos * step
            cy = pad_y
            cards_svg.append(
                f"""      <g transform="translate({cx}, {cy})">
        <rect x="0" y="0" width="{card_w}" height="{card_h}" rx="14" fill="{t['card_bg']}" stroke="{t['card_border']}" stroke-width="1"/>
        <g transform="translate({img_pad}, {img_pad})" clip-path="url(#imgClip)">
          <use href="#{img_id}" xlink:href="#{img_id}"/>
        </g>
        <rect x="{img_pad + 0.5}" y="{img_pad + 0.5}" width="{img_w - 1}" height="{img_h - 1}" rx="10" fill="none" stroke="{t['border']}" stroke-width="0.75" opacity="0.6"/>
      </g>"""
            )

    return f"""<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="Sliding image gallery">
  <style>
    @keyframes slideTrack {{
      0% {{ transform: translateX(0px); }}
      100% {{ transform: translateX(-{cycle_width}px); }}
    }}
    .gallery-track {{
      animation: slideTrack {duration_sec}s linear infinite;
      will-change: transform;
    }}
  </style>
  <defs>
    <clipPath id="frameClip">
      <rect x="1" y="1" width="{w - 2}" height="{h - 2}" rx="16"/>
    </clipPath>
    <clipPath id="imgClip">
      <rect x="0" y="0" width="{img_w}" height="{img_h}" rx="10"/>
    </clipPath>
    <linearGradient id="fadeLeft" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="{t['surface']}" stop-opacity="1"/>
      <stop offset="50%" stop-color="{t['surface']}" stop-opacity="0.65"/>
      <stop offset="100%" stop-color="{t['surface']}" stop-opacity="0"/>
    </linearGradient>
    <linearGradient id="fadeRight" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="{t['surface']}" stop-opacity="0"/>
      <stop offset="50%" stop-color="{t['surface']}" stop-opacity="0.65"/>
      <stop offset="100%" stop-color="{t['surface']}" stop-opacity="1"/>
    </linearGradient>
{chr(10).join(defs_images)}
  </defs>

  <g clip-path="url(#frameClip)">
    <rect x="0" y="0" width="{w}" height="{h}" fill="{t['surface']}"/>

    <g class="gallery-track">
{chr(10).join(cards_svg)}
    </g>

    <rect x="0" y="0" width="44" height="{h}" fill="url(#fadeLeft)" pointer-events="none"/>
    <rect x="{w - 44}" y="0" width="44" height="{h}" fill="url(#fadeRight)" pointer-events="none"/>
  </g>

  <rect x="0.5" y="0.5" width="{w - 1}" height="{h - 1}" rx="16" fill="none" stroke="{t['border']}" stroke-width="1"/>
</svg>
"""


def natural_key(path: Path) -> list[int | str]:
    """Sort filenames naturally so 1.jpg..9.jpg..10.jpg stay in numeric order."""
    return [int(tok) if tok.isdigit() else tok for tok in re.split(r"(\d+)", path.name.lower())]


def short_hash(content: str) -> str:
    return hashlib.sha256(content.encode("utf-8")).hexdigest()[:8]


def update_readme_cache_busters(hero_hash: str, gallery_hash: str | None) -> None:
    """Update ?v=<hash> query params in README.md so GitHub CDN refreshes immediately."""
    if not README_PATH.exists():
        return
    original = README_PATH.read_text(encoding="utf-8")
    updated = re.sub(
        r"(\./assets/hero\.svg)(?:\?v=[0-9a-f]+)?",
        rf"\1?v={hero_hash}",
        original,
    )
    if gallery_hash:
        updated = re.sub(
            r"(\./assets/gallery\.svg)(?:\?v=[0-9a-f]+)?",
            rf"\1?v={gallery_hash}",
            updated,
        )
    if updated != original:
        README_PATH.write_text(updated, encoding="utf-8")
        print(f"Updated README.md cache-buster (hero={hero_hash}, gallery={gallery_hash})")


def main() -> None:
    ASSETS_DIR.mkdir(parents=True, exist_ok=True)

    hero_svg = build_hero_svg()
    hero_out = ASSETS_DIR / "hero.svg"
    hero_out.write_text(hero_svg, encoding="utf-8")
    hero_hash = short_hash(hero_svg)

    image_paths: list[Path] = []
    if GALLERY_SRC_DIR.exists():
        image_paths = sorted(
            (
                p for p in GALLERY_SRC_DIR.iterdir()
                if p.is_file() and p.suffix.lower() in SUPPORTED_EXTS
            ),
            key=natural_key,
        )

    gallery_hash: str | None = None
    if image_paths:
        gallery_svg = build_gallery_svg(image_paths)
        gallery_out = ASSETS_DIR / "gallery.svg"
        gallery_out.write_text(gallery_svg, encoding="utf-8")
        gallery_hash = short_hash(gallery_svg)
        print(
            f"Generated hero.svg ({hero_out.stat().st_size // 1024}KB) and "
            f"gallery.svg ({gallery_out.stat().st_size // 1024}KB, {len(image_paths)} images)"
        )
    else:
        print(
            f"Generated hero.svg ({hero_out.stat().st_size // 1024}KB); "
            f"no images found in {GALLERY_SRC_DIR}, skipping gallery.svg."
        )

    update_readme_cache_busters(hero_hash, gallery_hash)


if __name__ == "__main__":
    main()

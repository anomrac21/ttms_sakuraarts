#!/usr/bin/env python3
"""Download section images (Pexels) and update content/*/_index.md."""
from __future__ import annotations

import re
import urllib.error
import urllib.request
from io import BytesIO
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CONTENT = ROOT / "content"
IMAGES_DIR = ROOT / "static" / "images"

PEX = "https://images.pexels.com/photos/{id}/pexels-photo-{id}.jpeg?auto=compress&cs=tinysrgb&w=900"

PEXELS: dict[str, tuple[str, str]] = {
    "hero.webp": (PEX.format(id="3572953"), "Pexels #3572953"),
    "promotions.webp": (PEX.format(id="2233348"), "Pexels #2233348"),
    "premium-rolls.webp": (PEX.format(id="3572953"), "Pexels #3572953"),
    "classic-rolls.webp": (PEX.format(id="2092500"), "Pexels #2092500"),
    "appetizers.webp": (PEX.format(id="248444"), "Pexels #248444"),
    "20-piece-sushi-platters.webp": (PEX.format(id="2484718"), "Pexels #2484718"),
    "poke-bowls.webp": (PEX.format(id="1279330"), "Pexels #1279330"),
    "pasta.webp": (PEX.format(id="2097090"), "Pexels #2097090"),
    "dessert.webp": (PEX.format(id="2089718"), "Pexels #2089718"),
    "slideshow-sushi.webp": (PEX.format(id="2092500"), "Pexels #2092500"),
    "slideshow-platter.webp": (PEX.format(id="2484718"), "Pexels #2484718"),
}

SECTIONS: dict[str, str] = {
    "promotions": "promotions.webp",
    "premium-rolls": "premium-rolls.webp",
    "classic-rolls": "classic-rolls.webp",
    "appetizers": "appetizers.webp",
    "20-piece-sushi-platters": "20-piece-sushi-platters.webp",
    "poke-bowls": "poke-bowls.webp",
    "pasta": "pasta.webp",
    "dessert": "dessert.webp",
}

WEIGHTS: dict[str, str] = {
    "promotions": "1",
    "premium-rolls": "2",
    "classic-rolls": "3",
    "appetizers": "4",
    "20-piece-sushi-platters": "5",
    "poke-bowls": "6",
    "pasta": "7",
    "dessert": "8",
}


def img(name: str) -> str:
    return f"images/{name}"


def download_pexels(filename: str, url: str) -> bool:
    from PIL import Image

    webp = IMAGES_DIR / filename
    IMAGES_DIR.mkdir(parents=True, exist_ok=True)
    try:
        req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
        with urllib.request.urlopen(req, timeout=30) as resp:
            data = resp.read()
    except urllib.error.HTTPError as e:
        print(f"SKIP {filename}: HTTP {e.code}")
        return webp.exists()
    Image.open(BytesIO(data)).save(webp, "WEBP", quality=85)
    print(f"OK {filename}")
    return True


def body_after_frontmatter(raw: str) -> str:
    if raw.count("---") < 2:
        return raw.strip()
    return raw.split("---", 2)[2].strip()


def update_section_index(section: str, image_file: str) -> None:
    path = CONTENT / section / "_index.md"
    if not path.exists():
        return
    raw = path.read_text(encoding="utf-8")
    title_m = re.search(r"^title:\s*(.+)$", raw, re.M)
    title = title_m.group(1).strip().strip('"') if title_m else section.replace("-", " ").title()
    weight = WEIGHTS.get(section, "1")
    body = body_after_frontmatter(raw)

    lines = [
        "---",
        f"title: {title}",
        f"weight: {weight}",
        f"icon: {img(image_file)}",
        "images:",
        f"    primary: {img(image_file)}",
        "---",
    ]
    if body:
        lines.extend(["", body])
    lines.append("")
    path.write_text("\n".join(lines), encoding="utf-8")


def update_home_index() -> None:
    path = CONTENT / "_index.md"
    body = body_after_frontmatter(path.read_text(encoding="utf-8"))
    if not body.strip():
        body = (
            "<p>Sakura Arts — sushi, poke bowls, and Japanese-inspired dishes "
            "in Woodbrook, Port of Spain.</p>"
        )
    text = (
        "---\n"
        'title: "Sakura Arts"\n'
        f"image: {img('hero.webp')}\n"
        "images:\n"
        f"    - image: {img('hero.webp')}\n"
        f"    - image: {img('premium-rolls.webp')}\n"
        f"    - image: {img('poke-bowls.webp')}\n"
        f"    - image: {img('classic-rolls.webp')}\n"
        "slideshow:\n"
        f"    - image: {img('hero.webp')}\n"
        f"    - image: {img('slideshow-sushi.webp')}\n"
        f"    - image: {img('slideshow-platter.webp')}\n"
        f"    - image: {img('poke-bowls.webp')}\n"
        f"    - image: {img('dessert.webp')}\n"
        "---"
    )
    text += f"\n\n{body}\n"
    path.write_text(text, encoding="utf-8")


def main() -> None:
    IMAGES_DIR.mkdir(parents=True, exist_ok=True)
    credits: list[str] = []

    for filename, (url, credit) in PEXELS.items():
        if download_pexels(filename, url):
            credits.append(f"- {filename} — {credit}")

    missing = [s for s, f in SECTIONS.items() if not (IMAGES_DIR / f).exists()]
    if missing:
        print("Missing:", ", ".join(missing))
        return

    for section, image_file in SECTIONS.items():
        update_section_index(section, image_file)

    if (IMAGES_DIR / "hero.webp").exists():
        update_home_index()

    (IMAGES_DIR / "IMAGE_CREDITS.txt").write_text(
        "Section photos (Pexels License — free to use):\n" + "\n".join(credits) + "\n",
        encoding="utf-8",
    )
    print("Section headers updated.")


if __name__ == "__main__":
    main()

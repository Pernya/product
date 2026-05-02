from pathlib import Path

from PIL import Image, ImageDraw, ImageFont


SOURCE = Path("/Users/sanalpernyaev/Downloads/LAW_32451.attach_LAW_523379_4.TIF")
OUT_DIR = Path("/Users/sanalpernyaev/Documents/Обсидиан/Обсидиан/output/pdf")
OUT_TIFF = OUT_DIR / "usn_2025_title_draft_filled.tif"
OUT_PDF = OUT_DIR / "usn_2025_title_draft_filled.pdf"
OUT_PNG = OUT_DIR / "usn_2025_title_draft_filled_preview.png"


FONT_CANDIDATES = [
    "/System/Library/Fonts/Supplemental/Courier New Bold.ttf",
    "/System/Library/Fonts/Supplemental/Courier New.ttf",
    "/System/Library/Fonts/Supplemental/Menlo.ttc",
    "/System/Library/Fonts/Supplemental/Andale Mono.ttf",
]


def load_font(size: int) -> ImageFont.FreeTypeFont:
    for candidate in FONT_CANDIDATES:
        path = Path(candidate)
        if path.exists():
            return ImageFont.truetype(str(path), size=size)
    return ImageFont.load_default()


FONT = load_font(42)
FONT_SMALL = load_font(38)


def draw_cells(draw: ImageDraw.ImageDraw, text: str, x: int, y: int, cell_w: int, cell_h: int, max_cells: int, font, y_shift: int = 0) -> None:
    text = text[:max_cells]
    for idx, ch in enumerate(text):
        if not ch:
            continue
        left = x + idx * cell_w
        bbox = draw.textbbox((0, 0), ch, font=font)
        tw = bbox[2] - bbox[0]
        th = bbox[3] - bbox[1]
        tx = left + (cell_w - tw) / 2
        ty = y + (cell_h - th) / 2 + y_shift
        draw.text((tx, ty), ch, fill=0, font=font)


def draw_wrapped_cells(draw: ImageDraw.ImageDraw, text: str, x: int, y: int, cell_w: int, cell_h: int, cols: int, rows: int, font, y_shift: int = 0) -> None:
    for i, ch in enumerate(text):
        if i >= cols * rows:
            break
        row = i // cols
        col = i % cols
        draw_cells(draw, ch, x + col * cell_w, y + row * cell_h, cell_w, cell_h, 1, font, y_shift=y_shift)


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)

    img = Image.open(SOURCE).convert("L")
    draw = ImageDraw.Draw(img)

    # Top fields
    draw_cells(draw, "081600094934", x=768, y=43, cell_w=60, cell_h=96, max_cells=12, font=FONT)
    draw_cells(draw, "0--", x=472, y=468, cell_w=60, cell_h=92, max_cells=3, font=FONT)
    draw_cells(draw, "34", x=1357, y=468, cell_w=60, cell_h=92, max_cells=2, font=FONT)
    draw_cells(draw, "2025", x=2182, y=468, cell_w=60, cell_h=92, max_cells=4, font=FONT)
    draw_cells(draw, "0800", x=808, y=586, cell_w=60, cell_h=92, max_cells=4, font=FONT)
    draw_cells(draw, "120", x=2235, y=586, cell_w=60, cell_h=92, max_cells=3, font=FONT)
    draw_cells(draw, "2", x=532, y=1565, cell_w=60, cell_h=90, max_cells=1, font=FONT_SMALL)
    draw_cells(draw, "004", x=172, y=1944, cell_w=60, cell_h=92, max_cells=4, font=FONT)
    draw_cells(draw, "000", x=2274, y=1944, cell_w=60, cell_h=92, max_cells=3, font=FONT)

    # Main taxpayer name block
    draw_wrapped_cells(
        draw,
        "ПЕРНЯЕВ САНАЛ ЭРДЕНИЕВИЧ",
        x=58,
        y=706,
        cell_w=60,
        cell_h=93,
        cols=39,
        rows=4,
        font=FONT,
    )

    img.save(OUT_PNG)
    img.convert("RGB").save(OUT_PDF, resolution=300.0)

    mono = img.point(lambda v: 255 if v > 200 else 0, mode="1")
    mono.save(OUT_TIFF, compression="group4")


if __name__ == "__main__":
    main()

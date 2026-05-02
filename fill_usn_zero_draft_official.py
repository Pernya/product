from io import BytesIO
from pathlib import Path

import fitz
from PIL import Image, ImageDraw, ImageFont


BASE_DIR = Path("/Users/sanalpernyaev/Documents/Обсидиан/Обсидиан/output/pdf")
BLANK_PDF = BASE_DIR / "usn_official_blank_2025.pdf"
FINAL_PDF = BASE_DIR / "usn_2025_filled_final.pdf"
PREVIEW_DIR = BASE_DIR / "usn_zero_previews"

SCALE = 4
TITLE_SOURCE_W = 2480
TITLE_SOURCE_H = 3508


FONT_CANDIDATES = [
    "/System/Library/Fonts/Supplemental/Courier New Bold.ttf",
    "/System/Library/Fonts/Supplemental/Courier New.ttf",
    "/System/Library/Fonts/Supplemental/Menlo.ttc",
]


def load_font(size: int) -> ImageFont.FreeTypeFont:
    for candidate in FONT_CANDIDATES:
        path = Path(candidate)
        if path.exists():
            return ImageFont.truetype(str(path), size=size)
    return ImageFont.load_default()


FONT = load_font(42)
FONT_SMALL = load_font(38)


def render_page(doc: fitz.Document, page_index: int) -> Image.Image:
    pix = doc[page_index].get_pixmap(matrix=fitz.Matrix(SCALE, SCALE), alpha=False)
    return Image.open(BytesIO(pix.tobytes("png"))).convert("L")


def draw_cells(
    draw: ImageDraw.ImageDraw,
    text: str,
    x: int,
    y: int,
    cell_w: int,
    cell_h: int,
    max_cells: int,
    font,
    x_shift: int = 0,
    y_shift: int = 0,
) -> None:
    text = text[:max_cells]
    for idx, ch in enumerate(text):
        left = x + idx * cell_w
        bbox = draw.textbbox((0, 0), ch, font=font)
        tx = left + cell_w / 2 - (bbox[0] + bbox[2]) / 2 + x_shift
        ty = y + cell_h / 2 - (bbox[1] + bbox[3]) / 2 + y_shift
        draw.text((tx, ty), ch, fill=0, font=font)


def draw_text(draw: ImageDraw.ImageDraw, text: str, x: int, y: int, font) -> None:
    draw.text((x, y), text, fill=0, font=font)


def draw_rate(
    draw: ImageDraw.ImageDraw,
    whole: str,
    frac: str,
    x: int,
    y: int,
    cell_w: int,
    cell_h: int,
    font,
    x_shift: int = 0,
    y_shift: int = 0,
) -> None:
    draw_cells(draw, whole, x, y, cell_w, cell_h, len(whole), font, x_shift=x_shift, y_shift=y_shift)
    draw_cells(draw, frac, x + cell_w * 3, y, cell_w, cell_h, len(frac), font, x_shift=x_shift, y_shift=y_shift)


def title_coord(x: int, y: int, w: int = 0, h: int = 0) -> tuple[int, int, int, int]:
    sx = 2381 / TITLE_SOURCE_W
    sy = 3368 / TITLE_SOURCE_H
    return int(x * sx), int(y * sy), int(w * sx), int(h * sy)


def fill_title_page(img: Image.Image) -> None:
    draw = ImageDraw.Draw(img)

    x, y, cw, ch = title_coord(768, 43, 60, 96)
    draw_cells(draw, "081600094934", x, y, cw, ch, 12, FONT)

    x, y, cw, ch = title_coord(472, 468, 60, 92)
    draw_cells(draw, "0--", x, y, cw, ch, 3, FONT)

    x, y, cw, ch = title_coord(1357, 468, 60, 92)
    draw_cells(draw, "34", x, y, cw, ch, 2, FONT)

    x, y, cw, ch = title_coord(2182, 468, 60, 92)
    draw_cells(draw, "2025", x, y, cw, ch, 4, FONT)

    x, y, cw, ch = title_coord(808, 586, 60, 92)
    draw_cells(draw, "0800", x, y, cw, ch, 4, FONT)

    x, y, cw, ch = title_coord(2235, 586, 60, 92)
    draw_cells(draw, "120", x, y, cw, ch, 3, FONT)

    x, y, cw, ch = title_coord(58, 706, 60, 93)
    text = "ПЕРНЯЕВ САНАЛ ЭРДЕНИЕВИЧ"
    idx = 0
    for row in range(4):
        for col in range(39):
            if idx >= len(text):
                break
            chv = text[idx]
            draw_cells(draw, chv, x + col * cw, y + row * ch, cw, ch, 1, FONT)
            idx += 1
        if idx >= len(text):
            break

    x, y, cw, ch = title_coord(532, 1533, 60, 90)
    draw_cells(draw, "2", x, y, cw, ch, 1, FONT_SMALL)

    # Контактный телефон без пробелов, скобок и дефисов.
    x, y, cw, ch = title_coord(655, 1335, 60, 92)
    draw_cells(draw, "79332763114", x, y, cw, ch, 16, FONT_SMALL)

    # Всего страниц декларации и количество приложений.
    x, y, cw, ch = title_coord(172, 1944, 60, 92)
    draw_cells(draw, "0004", x, y, cw, ch, 4, FONT)

    x, y, cw, ch = title_coord(2274, 1944, 60, 92)
    draw_cells(draw, "000", x, y, cw, ch, 3, FONT)

    # Для ИП в этом блоке ставится только код "1"; ФИО здесь не заполняется.
    draw_cells(draw, "1", 146, 2324, 60, 90, 1, FONT_SMALL)

def fill_top_common(draw: ImageDraw.ImageDraw, page_no: str, inn_cell_w: int = 60) -> None:
    draw_cells(draw, "081600094934", 734, 39, inn_cell_w, 100, 12, FONT)
    draw_cells(draw, page_no, 1362, 142, 60, 82, 3, FONT)


def fill_section_1_2(img: Image.Image) -> None:
    draw = ImageDraw.Draw(img)
    fill_top_common(draw, "002", inn_cell_w=56)

    field_x = 1586
    cell_w = 56
    cell_h = 72
    rows = {
        "010": (618, "85701000---"),
        "020": (754, "0"),
        "040": (1041, "0"),
        "070": (1552, "0"),
        "100": (2063, "0"),
    }
    for y, value in rows.values():
        max_cells = 11 if value.startswith("85701000") else 16
        draw_cells(draw, value, field_x, y - 12, cell_w, cell_h, max_cells, FONT)


def fill_section_2_2_a(img: Image.Image) -> None:
    draw = ImageDraw.Draw(img)
    fill_top_common(draw, "003", inn_cell_w=56)

    field_x = 1630
    cell_w = 56
    cell_h = 72
    rows = {
        "210": 563,
        "211": 660,
        "212": 756,
        "213": 852,
        "220": 989,
        "221": 1085,
        "222": 1182,
        "223": 1278,
        "230": 1409,
    }
    values = {
        "210": "0",
        "211": "0",
        "212": "0",
        "213": "0",
        "220": "0",
        "221": "0",
        "222": "869",
        "223": "23557",
        "230": "0",
    }
    shifts = {
        "223": (10, 0),
        "230": (10, -23),
    }
    for code, y in rows.items():
        x_shift, y_shift = shifts.get(code, (0, 0))
        draw_cells(draw, values[code], field_x, y - 12, cell_w, cell_h, 16, FONT, x_shift=x_shift, y_shift=y_shift)

    loss_rows = {
        "252": (2112, "869", 0, 0),
        "253": (2209, "23557", 0, -10),
    }
    for y, value, x_shift, y_shift in loss_rows.values():
        draw_cells(draw, value, field_x, y - 12, cell_w, cell_h, 16, FONT, x_shift=x_shift, y_shift=y_shift)

    rate_x = 1640
    rate_rows = [2330, 2426, 2523, 2618]
    for y in rate_rows:
        draw_rate(draw, "15", "0", rate_x, y - 12, cell_w, cell_h, FONT_SMALL)


def fill_section_2_2_b(img: Image.Image) -> None:
    draw = ImageDraw.Draw(img)
    fill_top_common(draw, "004", inn_cell_w=58)

    field_x = 1630
    cell_w = 56
    cell_h = 72
    x_offset = 16
    y_offset = -36
    zero_rows = [521, 643, 764, 886, 1076]
    for y in zero_rows:
        draw_cells(draw, "0", field_x, y - 12, cell_w, cell_h, 16, FONT, x_shift=x_offset, y_shift=y_offset)

    draw_cells(draw, "19328", field_x, 1368 - 12, cell_w, cell_h, 16, FONT, x_shift=x_offset, y_shift=y_offset)

    short_x = 1630
    short_rows = [1480, 1591, 1702]
    for y in short_rows:
        draw_cells(draw, "0", short_x, y - 12, cell_w, cell_h, 8, FONT, x_shift=x_offset, y_shift=y_offset)


def save_outputs(images: list[Image.Image]) -> None:
    PREVIEW_DIR.mkdir(parents=True, exist_ok=True)
    for idx, image in enumerate(images, start=1):
        image.save(PREVIEW_DIR / f"final_page_{idx}.png")

    rgb_images = [img.convert("RGB") for img in images]
    rgb_images[0].save(FINAL_PDF, save_all=True, append_images=rgb_images[1:], resolution=300.0)


def main() -> None:
    doc = fitz.open(BLANK_PDF)
    pages = [
        render_page(doc, 0),
        render_page(doc, 2),
        render_page(doc, 7),
        render_page(doc, 8),
    ]

    fill_title_page(pages[0])
    fill_section_1_2(pages[1])
    fill_section_2_2_a(pages[2])
    fill_section_2_2_b(pages[3])
    save_outputs(pages)


if __name__ == "__main__":
    main()

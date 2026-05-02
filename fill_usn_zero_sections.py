from pathlib import Path

import fitz
from pypdf import PdfReader, PdfWriter


BASE_DIR = Path("/Users/sanalpernyaev/Documents/Обсидиан/Обсидиан/output/pdf")
BLANK_PDF = BASE_DIR / "usn_official_blank_2025.pdf"
TITLE_PDF = BASE_DIR / "usn_2025_title_draft_filled.pdf"
SECTIONS_PDF = BASE_DIR / "usn_2025_zero_sections.pdf"
FINAL_PDF = BASE_DIR / "usn_2025_zero_income_draft.pdf"
PREVIEW_DIR = BASE_DIR / "usn_zero_previews"

INN = "081600094934"
OKTMO = "85701000"


def spaced(text: str) -> str:
    return " ".join(text)


def put(page: fitz.Page, rect: tuple[float, float, float, float], text: str, size: float = 14, align: int = fitz.TEXT_ALIGN_LEFT) -> None:
    page.insert_textbox(
        fitz.Rect(*rect),
        text,
        fontname="cour",
        fontsize=size,
        color=(0, 0, 0),
        align=align,
        overlay=True,
    )


def find_row_y(page: fitz.Page, code: str) -> float:
    words = page.get_text("words")
    candidates = [w for w in words if w[4] == code and w[0] > 350]
    if not candidates:
        raise ValueError(f"Row code {code} not found on page {page.number + 1}")
    return candidates[0][1]


def fill_top(page: fitz.Page, page_no: str) -> None:
    put(page, (183, 12, 360, 30), spaced(INN), size=15)
    put(page, (340, 36, 386, 53), spaced(page_no), size=15, align=fitz.TEXT_ALIGN_CENTER)


def fill_page_1_2(page: fitz.Page) -> None:
    fill_top(page, "002")
    row_field = {
        "010": OKTMO,
        "020": "0",
        "040": "0",
        "070": "0",
        "100": "0",
    }
    for code, value in row_field.items():
        y = find_row_y(page, code)
        put(page, (396, y - 3, 570, y + 11), value, size=14)


def fill_page_2_2_a(page: fitz.Page) -> None:
    fill_top(page, "003")
    zero_rows = ["210", "211", "212", "213", "220", "221", "222", "223"]
    for code in zero_rows:
        y = find_row_y(page, code)
        put(page, (412, y - 3, 588, y + 11), "0", size=14)

    for code in ["260", "261", "262", "263"]:
        y = find_row_y(page, code)
        put(page, (412, y - 5, 470, y + 12), "15.0", size=13)


def fill_page_2_2_b(page: fitz.Page) -> None:
    fill_top(page, "004")
    for code in ["270", "271", "272", "273", "280", "300", "310", "320"]:
        y = find_row_y(page, code)
        x1 = 505 if code in {"300", "310", "320"} else 588
        put(page, (412, y - 3, x1, y + 11), "0", size=14)

    y = find_row_y(page, "290")
    put(page, (412, y - 3, 588, y + 11), "19328.42", size=14)


def build_sections() -> None:
    src = fitz.open(BLANK_PDF)
    out = fitz.open()
    out.insert_pdf(src, from_page=2, to_page=2)
    out.insert_pdf(src, from_page=7, to_page=8)

    fill_page_1_2(out[0])
    fill_page_2_2_a(out[1])
    fill_page_2_2_b(out[2])

    out.save(SECTIONS_PDF)


def merge_final() -> None:
    writer = PdfWriter()
    for path in [TITLE_PDF, SECTIONS_PDF]:
        reader = PdfReader(str(path))
        for page in reader.pages:
            writer.add_page(page)
    with FINAL_PDF.open("wb") as f:
        writer.write(f)


def render_previews() -> None:
    PREVIEW_DIR.mkdir(parents=True, exist_ok=True)
    pdf = fitz.open(FINAL_PDF)
    for i in range(len(pdf)):
        pix = pdf[i].get_pixmap(matrix=fitz.Matrix(2, 2), alpha=False)
        pix.save(str(PREVIEW_DIR / f"final_page_{i + 1}.png"))


def main() -> None:
    build_sections()
    merge_final()
    render_previews()


if __name__ == "__main__":
    main()

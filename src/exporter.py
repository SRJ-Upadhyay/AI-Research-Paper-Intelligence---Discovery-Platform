#Exporter - BibTeX citations and PDF reports (Feature E)

import re
from io import BytesIO

# Importing Libraries
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import cm
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle


# ---------- Step 1: BibTeX ----------
def last_first(name: str) -> str:
    parts = name.split()
    return f"{parts[-1]}, {' '.join(parts[:-1])}" if len(parts) > 1 else name


def escape_bibtex(text: str) -> str:
    for char in ["&", "%", "$", "#", "_"]:
        text = text.replace(char, "\\" + char)
    return text


def make_key(paper: dict) -> str:
    authors = paper.get("authors") or ["unknown"]
    last = re.sub(r"[^a-z0-9]", "", authors[0].split()[-1].lower()) or "paper"
    words = [re.sub(r"[^a-z0-9]", "", word.lower()) for word in paper["title"].split()]
    first = next((word for word in words if len(word) > 3), "paper")
    return f"{last}{paper.get('year') or ''}{first}"


def make_bibtex(paper: dict) -> str:
    authors = " and ".join(last_first(a) for a in paper.get("authors", [])) or "Unknown"
    fields = {"title": "{" + escape_bibtex(paper["title"]) + "}", "author": authors}

    if paper.get("year"):
        fields["year"] = str(paper["year"])

    if paper.get("source") == "arxiv":
        entry = "article"
        fields["journal"] = f"arXiv preprint arXiv:{paper['arxiv_id']}"
        fields["eprint"] = paper["arxiv_id"]
        fields["archivePrefix"] = "arXiv"
        fields["primaryClass"] = paper["category"]
        fields["url"] = paper["url"]
    else:
        entry = "misc"
        fields["note"] = "Uploaded PDF"

    body = ",\n".join(f"  {name}={{{value}}}" for name, value in fields.items())
    return f"@{entry}{{{make_key(paper)},\n{body}\n}}"


def make_bibtex_file(papers: list) -> str:
    return "\n\n".join(make_bibtex(paper) for paper in papers) + "\n"


def format_reference(number: int, paper: dict) -> str:
    authors = paper.get("authors", [])
    names = ", ".join(authors[:3]) + (" et al." if len(authors) > 3 else "")
    return f"[{number}] {names}. *{paper['title']}*. {paper.get('year', '')}. {paper.get('url', '')}"


# ---------- Step 2: PDF report ----------
# Built-in PDF fonts only support latin-1, so common symbols are swapped first
SYMBOLS = {"‘": "'", "’": "'", "“": '"', "”": '"', "–": "-", "—": "-", "…": "...",
           "→": "->", "≥": ">=", "≤": "<=", "×": "x", "−": "-", "≈": "~"}


def to_latin1(text: str) -> str:
    for old, new in SYMBOLS.items():
        text = text.replace(old, new)
    return text.encode("latin-1", "replace").decode("latin-1")


def inline_markup(text: str) -> str:
    text = text.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
    text = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", text)
    text = re.sub(r"(?<!\*)\*(?!\s)(.+?)(?<!\s)\*(?!\*)", r"<i>\1</i>", text)
    return re.sub(r"`(.+?)`", r"<font face='Courier'>\1</font>", text)


def make_paragraph(text: str, style, **kwargs):
    try:
        return Paragraph(inline_markup(text), style, **kwargs)
    except ValueError:
        return Paragraph(text.replace("&", "&amp;").replace("<", "&lt;"), style, **kwargs)


def make_table(rows: list, width: float):
    columns = max(len(row) for row in rows)
    rows = [row + [""] * (columns - len(row)) for row in rows]
    table = Table(rows, colWidths=[width / columns] * columns, repeatRows=1)
    table.setStyle(TableStyle([
        ("GRID", (0, 0), (-1, -1), 0.4, colors.grey),
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#E9EEEC")),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
    ]))
    return table


def report_to_pdf(markdown_text: str, title: str = "Research Report") -> bytes:
    buffer = BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=A4, leftMargin=2 * cm, rightMargin=2 * cm,
                            topMargin=2 * cm, bottomMargin=2 * cm, title=to_latin1(title))
    styles = getSampleStyleSheet()
    body = styles["BodyText"]
    bullet = ParagraphStyle("bullet", parent=body, leftIndent=14, bulletIndent=4)

    story, table_rows = [], []
    for raw_line in to_latin1(markdown_text).splitlines():
        line = raw_line.strip()

        if line.startswith("|"):
            if not re.fullmatch(r"\|[\s:\-|]+\|?", line):
                table_rows.append([make_paragraph(cell.strip(), body) for cell in line.strip("|").split("|")])
            continue
        if table_rows:
            story.append(make_table(table_rows, doc.width))
            story.append(Spacer(1, 8))
            table_rows = []

        if not line:
            story.append(Spacer(1, 6))
        elif line.startswith("### "):
            story.append(make_paragraph(line[4:], styles["Heading3"]))
        elif line.startswith("## "):
            story.append(make_paragraph(line[3:], styles["Heading2"]))
        elif line.startswith("# "):
            story.append(make_paragraph(line[2:], styles["Title"]))
        elif re.match(r"^[-*] ", line):
            story.append(make_paragraph(line[2:], bullet, bulletText="•"))
        else:
            story.append(make_paragraph(line, body))

    if table_rows:
        story.append(make_table(table_rows, doc.width))

    doc.build(story)
    return buffer.getvalue()

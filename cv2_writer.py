"""
cv2_writer.py
=============
Renders the same data as CV1, but in the **classic / old CV layout**:

    CURRICULUM VITAE
    <NAME>

    [contact info on left  | profile photo on right]

    <SECTION HEADING>          ← bordered heading
    section content rendered in classic style:
      - Projects: "• <Title>"  + italic "<duration | subtitle>" + sub-bullets
      - Skills:   "• <Label>: <content>"
      - Certs:    "• <Title>, <meta>  (verify Link)"
      - Education: "1. <name>" then "Institute:", "Passing Year:", "Result:"
      - Languages: "• Bengali – Native"
      - References: "REFERENCE (n)" heading, each ref multi-line

    Declaration paragraph (standard line)
    [signature image]
    <NAME>

The actual data (sections, entries, certifications etc.) is shared with
CV1 – this module just renders it differently.
"""
from __future__ import annotations

import os
from pathlib import Path
from typing import Iterable

from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Inches, Pt, RGBColor


DECLARATION = (
    "I, the undersigned, declare that the information provided in this "
    "CV is true to the best of my belief and knowledge and correctly "
    "describes myself."
)


# ---------------------------------------------------------------------------
# Low-level styling helpers
# ---------------------------------------------------------------------------

def _set_default_font(doc: Document, name: str = "Calibri", size: int = 11) -> None:
    style = doc.styles["Normal"]
    style.font.name = name
    style.font.size = Pt(size)


def _set_margins(doc: Document, top=0.55, bottom=0.55, left=0.7, right=0.7) -> None:
    for section in doc.sections:
        section.top_margin = Inches(top)
        section.bottom_margin = Inches(bottom)
        section.left_margin = Inches(left)
        section.right_margin = Inches(right)


def _add_run(p, text: str, *, bold: bool = False, italic: bool = False,
             size: int | None = None, color: str | None = None,
             underline: bool = False):
    run = p.add_run(text)
    run.bold = bold
    run.italic = italic
    if size is not None:
        run.font.size = Pt(size)
    if color:
        run.font.color.rgb = RGBColor.from_string(color)
    if underline:
        run.underline = True
    return run


def _border_below(p, color: str = "000000", sz: int = 6) -> None:
    pPr = p._p.get_or_add_pPr()
    pBdr = OxmlElement("w:pBdr")
    bottom = OxmlElement("w:bottom")
    bottom.set(qn("w:val"), "single")
    bottom.set(qn("w:sz"), str(sz))
    bottom.set(qn("w:space"), "1")
    bottom.set(qn("w:color"), color)
    pBdr.append(bottom)
    pPr.append(pBdr)


def _heading(doc: Document, text: str) -> None:
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(10)
    p.paragraph_format.space_after = Pt(4)
    _border_below(p)
    _add_run(p, text, bold=True, size=12)


def _no_borders(table) -> None:
    tbl = table._tbl
    tblPr = tbl.find(qn("w:tblPr"))
    if tblPr is None:
        tblPr = OxmlElement("w:tblPr")
        tbl.insert(0, tblPr)
    tblBorders = OxmlElement("w:tblBorders")
    for n in ("top", "left", "bottom", "right", "insideH", "insideV"):
        e = OxmlElement(f"w:{n}")
        e.set(qn("w:val"), "nil")
        tblBorders.append(e)
    tblPr.append(tblBorders)


def _cell_width(cell, cm: float) -> None:
    tcPr = cell._tc.get_or_add_tcPr()
    tcW = tcPr.find(qn("w:tcW"))
    if tcW is None:
        tcW = OxmlElement("w:tcW")
        tcPr.append(tcW)
    tcW.set(qn("w:w"), str(int(cm * 567)))
    tcW.set(qn("w:type"), "dxa")


# ---------------------------------------------------------------------------
# Top header (title + name + contact + photo)
# ---------------------------------------------------------------------------

def _add_title(doc: Document) -> None:
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_after = Pt(2)
    _add_run(p, "CURRICULUM VITAE", bold=True, size=16)


def _add_name(doc: Document, name: str) -> None:
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_after = Pt(8)
    _add_run(p, name, bold=True, size=14)


def _derive_contact(header: dict) -> dict:
    """Pick out phone / email / linkedin / portfolio / address from header items."""
    phone = email = linkedin = portfolio = address = ""
    for it in header.get("contact_items", []) or []:
        text = (it.get("text") or "").strip()
        link = (it.get("link") or "").strip()
        if not text and not link:
            continue
        # Phone: starts with + or contains digits and looks like a number
        if not phone and text.startswith("+"):
            phone = text
            continue
        # Email
        if not email and ("@" in text or link.startswith("mailto:")):
            email = text or link.replace("mailto:", "")
            continue
        # LinkedIn
        if not linkedin and ("linkedin" in text.lower() or "linkedin" in link.lower()):
            linkedin = link or text
            continue
        # Portfolio
        if not portfolio and ("portfolio" in text.lower() or
                              (link and "linkedin" not in link.lower() and link.startswith("http"))):
            portfolio = link or text
            continue
        # Anything else without a link → treat as address
        if not address and not link:
            address = text
    return {"phone": phone, "email": email, "linkedin": linkedin,
            "portfolio": portfolio, "address": address}


def _add_contact_block(doc: Document, data: dict, assets_dir: Path) -> None:
    contact = _derive_contact(data.get("header", {}) or {})
    profile_name = (data.get("images", {}) or {}).get("profile") or ""

    table = doc.add_table(rows=1, cols=2)
    _no_borders(table)
    left, right = table.rows[0].cells
    _cell_width(left, 13.5)
    _cell_width(right, 4.5)

    # Wipe default empty paragraphs in cells
    for cell in (left, right):
        for p in list(cell._tc):
            if p.tag == qn("w:p"):
                cell._tc.remove(p)

    def field(cell, label: str, value: str, *, link: str = "") -> None:
        if not value and not link:
            return
        p = cell.add_paragraph()
        p.paragraph_format.space_after = Pt(2)
        _add_run(p, f"{label}: ", bold=True)
        if link:
            _add_run(p, value or link, color="0563C1", underline=True)
        else:
            _add_run(p, value)

    if contact["address"] or contact["phone"]:
        p = left.add_paragraph()
        p.paragraph_format.space_after = Pt(2)
        if contact["address"]:
            _add_run(p, "Address: ", bold=True)
            _add_run(p, contact["address"])
        if contact["phone"]:
            if contact["address"]:
                _add_run(p, "    ")
            _add_run(p, "Mobile No: ", bold=True)
            _add_run(p, contact["phone"])
    field(left, "E-Mail", contact["email"])
    field(left, "LinkedIn", contact["linkedin"], link=contact["linkedin"])
    field(left, "Portfolio", contact["portfolio"], link=contact["portfolio"])
    if not any(p.text for p in left.paragraphs):
        left.add_paragraph()  # avoid empty table cell error

    rp = right.add_paragraph()
    rp.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    if profile_name:
        full = assets_dir / profile_name
        if full.exists():
            try:
                rp.add_run().add_picture(str(full), width=Inches(1.4))
            except Exception:
                pass


# ---------------------------------------------------------------------------
# Section renderers
# ---------------------------------------------------------------------------

def _render_text(doc: Document, sec: dict) -> None:
    body = (sec.get("body") or "").strip()
    if not body:
        return
    p = doc.add_paragraph(body)
    p.paragraph_format.space_after = Pt(6)


def _render_skills(doc: Document, sec: dict) -> None:
    for row in sec.get("rows", []):
        if row.get("visible") is False:
            continue
        label = (row.get("label") or "").strip()
        content = (row.get("content") or "").strip()
        if not (label or content):
            continue
        p = doc.add_paragraph(style="List Bullet")
        p.paragraph_format.space_after = Pt(0)
        if label:
            _add_run(p, f"{label}: ", bold=True)
        if content:
            _add_run(p, content)


def _render_entries(doc: Document, sec: dict) -> None:
    """Projects-style: bullet w/ bold name, italic meta line, sub-bullets."""
    for ent in sec.get("entries", []):
        if ent.get("visible") is False:
            continue
        p = doc.add_paragraph(style="List Bullet")
        p.paragraph_format.space_before = Pt(4)
        p.paragraph_format.space_after = Pt(0)
        _add_run(p, ent.get("name", ""), bold=True)

        link = (ent.get("link") or "").strip()
        link_label = (ent.get("link_label") or "").strip()
        if link and link_label:
            _add_run(p, "  ")
            _add_hyperlink_in_paragraph(p, doc, link, link_label)

        meta_parts = [s for s in (ent.get("duration", ""), ent.get("subtitle", "")) if s]
        if meta_parts:
            sp = doc.add_paragraph()
            sp.paragraph_format.left_indent = Inches(0.3)
            sp.paragraph_format.space_after = Pt(2)
            _add_run(sp, " | ".join(meta_parts), italic=True, size=10)

        for b in ent.get("bullets", []):
            if not b.strip():
                continue
            bp = doc.add_paragraph(style="List Bullet 2")
            bp.paragraph_format.space_after = Pt(0)
            _add_run(bp, b)

    tl = sec.get("trailing_line") or {}
    items = [s for s in (tl.get("items") or []) if s.strip()]
    if items:
        p = doc.add_paragraph(style="List Bullet")
        p.paragraph_format.space_before = Pt(6)
        p.paragraph_format.space_after = Pt(2)
        _add_run(p, f"{tl.get('label', 'Other')} Projects", bold=True)
        for it in items:
            bp = doc.add_paragraph(style="List Bullet 2")
            bp.paragraph_format.space_after = Pt(0)
            _add_run(bp, it)


def _render_bullet_list(doc: Document, sec: dict) -> None:
    """Certifications-style: '• Title, meta  (verify Link)'."""
    for it in sec.get("items", []):
        if it.get("visible") is False:
            continue
        title = (it.get("title") or "").strip()
        meta = (it.get("meta") or "").strip()
        link = (it.get("link") or "").strip()
        if not title:
            continue
        p = doc.add_paragraph(style="List Bullet")
        p.paragraph_format.space_after = Pt(0)
        _add_run(p, title, bold=True)
        if meta:
            _add_run(p, f", {meta}")
        if link:
            _add_run(p, "  ")
            _add_hyperlink_in_paragraph(p, doc, link, "verify Link",
                                        wrap_with_parens=True)


def _add_hyperlink_in_paragraph(p, doc, url: str, label: str,
                                wrap_with_parens: bool = False) -> None:
    """Append a styled clickable hyperlink at the end of paragraph p.

    If wrap_with_parens is True, wraps the label in (parens), like '(verify Link)'.
    Otherwise wraps in [brackets], like the project link convention.
    """
    from docx.oxml.shared import OxmlElement, qn
    rid = doc.part.relate_to(
        url,
        "http://schemas.openxmlformats.org/officeDocument/2006/relationships/hyperlink",
        is_external=True,
    )
    h = OxmlElement("w:hyperlink")
    h.set(qn("r:id"), rid)
    h.set(qn("w:history"), "1")

    open_ch, close_ch = ("(", ")") if wrap_with_parens else ("[", "]")

    def make_run(text, *, color=None):
        r = OxmlElement("w:r")
        rPr = OxmlElement("w:rPr")
        if color:
            c = OxmlElement("w:color")
            c.set(qn("w:val"), color)
            rPr.append(c)
        u = OxmlElement("w:u")
        u.set(qn("w:val"), "single")
        rPr.append(u)
        r.append(rPr)
        t = OxmlElement("w:t")
        t.text = text
        r.append(t)
        return r

    h.append(make_run(open_ch, color="0563C1"))
    h.append(make_run(label, color="0563C1"))
    h.append(make_run(close_ch, color="0563C1"))
    p._p.append(h)


def _render_education(doc: Document, sec: dict) -> None:
    """Old-style numbered education with Institute / Passing Year / Result labels."""
    visible_entries = [e for e in sec.get("entries", []) if e.get("visible") is not False]
    for i, ent in enumerate(visible_entries, start=1):
        p = doc.add_paragraph()
        p.paragraph_format.space_before = Pt(4)
        p.paragraph_format.space_after = Pt(2)
        _add_run(p, f"{i}. ", bold=True)
        _add_run(p, ent.get("name", ""), bold=True)

        sub = (ent.get("subtitle") or "").strip()
        right = (ent.get("right") or "").strip()
        right_sub = (ent.get("right_sub") or "").strip()
        if sub:
            sp = doc.add_paragraph()
            sp.paragraph_format.left_indent = Inches(0.3)
            sp.paragraph_format.space_after = Pt(0)
            _add_run(sp, "Institute: ", bold=True)
            _add_run(sp, sub)
        if right:
            sp = doc.add_paragraph()
            sp.paragraph_format.left_indent = Inches(0.3)
            sp.paragraph_format.space_after = Pt(0)
            _add_run(sp, "Passing Year: ", bold=True)
            _add_run(sp, right)
        if right_sub:
            sp = doc.add_paragraph()
            sp.paragraph_format.left_indent = Inches(0.3)
            sp.paragraph_format.space_after = Pt(2)
            _add_run(sp, "Result: ", bold=True)
            _add_run(sp, right_sub)


def _render_inline_list(doc: Document, sec: dict) -> None:
    """Languages-style: '• Bengali – Native'."""
    for it in sec.get("items", []):
        if it.get("visible") is False:
            continue
        bold = (it.get("bold") or "").strip()
        rest = (it.get("rest") or "").strip()
        if not (bold or rest):
            continue
        p = doc.add_paragraph(style="List Bullet")
        p.paragraph_format.space_after = Pt(0)
        if bold:
            _add_run(p, bold, bold=True)
        # Convert " (Native)" -> " – Native" for the classic look
        cleaned = rest.strip().lstrip("(").rstrip(")").strip()
        if cleaned:
            _add_run(p, f" – {cleaned}")


def _render_reference(doc: Document, sec: dict, *, heading_text: str) -> str:
    """Render references and return the actual heading text used (e.g. 'REFERENCE (2)')."""
    all_items = sec.get("items") or []
    if not all_items:
        legacy = {"name": sec.get("name", ""), "rest": sec.get("rest", ""),
                  "details": sec.get("details", "")}
        if any(legacy.values()):
            all_items = [legacy]

    # Only count and render visible items
    items = [r for r in all_items if r.get("visible") is not False]

    base = heading_text.strip()
    while base.endswith(")") and "(" in base:
        base = base[:base.rfind("(")].strip()
    final_heading = f"{base} ({len(items)})" if items else base

    for i, ref in enumerate(items):
        if i > 0:
            spacer = doc.add_paragraph()
            spacer.paragraph_format.space_after = Pt(2)
        np = doc.add_paragraph()
        np.paragraph_format.space_after = Pt(0)
        _add_run(np, ref.get("name", ""), bold=True)

        rest = (ref.get("rest") or "").strip().lstrip("\u2014\u2013-").strip()
        if rest:
            for piece in [s.strip() for s in rest.split(",")]:
                if not piece:
                    continue
                pp = doc.add_paragraph(piece)
                pp.paragraph_format.space_after = Pt(0)

        details = (ref.get("details") or "").strip()
        if details:
            for piece in [s.strip() for s in details.split("|")]:
                if not piece:
                    continue
                pp = doc.add_paragraph(piece)
                pp.paragraph_format.space_after = Pt(0)
    return final_heading


# ---------------------------------------------------------------------------
# Section dispatcher
# ---------------------------------------------------------------------------

def _render_section(doc: Document, sec: dict) -> None:
    kind = sec.get("type")
    title = (sec.get("title") or "").strip()

    # References want the count suffix on the heading. Render the body first,
    # then patch the heading. Simplest way: render heading first, then if it's
    # a reference section, edit the heading's text after we know the count.
    if kind == "reference":
        # Pre-compute count (only visible items) for the heading
        all_items = sec.get("items") or []
        if not all_items:
            legacy = {"name": sec.get("name", ""), "rest": sec.get("rest", ""),
                      "details": sec.get("details", "")}
            if any(legacy.values()):
                all_items = [legacy]
        visible_items = [r for r in all_items if r.get("visible") is not False]
        base = title
        while base.endswith(")") and "(" in base:
            base = base[:base.rfind("(")].strip()
        full_title = f"{base} ({len(visible_items)})" if visible_items else base
        if full_title:
            _heading(doc, full_title)
        _render_reference(doc, sec, heading_text=title)
        return

    if title:
        _heading(doc, title)

    if kind == "text":
        _render_text(doc, sec)
    elif kind == "skills":
        _render_skills(doc, sec)
    elif kind == "entries":
        _render_entries(doc, sec)
    elif kind == "bullet_list":
        _render_bullet_list(doc, sec)
    elif kind == "education":
        _render_education(doc, sec)
    elif kind == "inline_list":
        _render_inline_list(doc, sec)


# ---------------------------------------------------------------------------
# Footer (declaration + signature)
# ---------------------------------------------------------------------------

def _add_declaration_and_signature(doc: Document, data: dict, assets_dir: Path) -> None:
    p = doc.add_paragraph(DECLARATION)
    p.paragraph_format.space_before = Pt(14)
    p.paragraph_format.space_after = Pt(20)

    sig = (data.get("images", {}) or {}).get("signature") or ""
    if sig:
        full = assets_dir / sig
        if full.exists():
            sp = doc.add_paragraph()
            sp.alignment = WD_ALIGN_PARAGRAPH.RIGHT
            sp.paragraph_format.space_after = Pt(0)
            try:
                sp.add_run().add_picture(str(full), width=Inches(1.4))
            except Exception:
                pass

    np = doc.add_paragraph()
    np.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    np.paragraph_format.space_after = Pt(0)
    _add_run(np, data.get("header", {}).get("name", ""), bold=True)


# ---------------------------------------------------------------------------
# Public entry point
# ---------------------------------------------------------------------------

def build_cv2(template_path: str, output_docx: str, data: dict,
              assets_dir: str | os.PathLike) -> str:
    """Render the full CV in classic / old format."""
    assets_path = Path(assets_dir)
    doc = Document()
    _set_default_font(doc)
    _set_margins(doc)

    _add_title(doc)
    _add_name(doc, data.get("header", {}).get("name", ""))
    _add_contact_block(doc, data, assets_path)

    for sec in data.get("sections", []) or []:
        if sec.get("visible") is False:
            continue
        _render_section(doc, sec)

    _add_declaration_and_signature(doc, data, assets_path)

    out_dir = os.path.dirname(os.path.abspath(output_docx))
    if out_dir:
        os.makedirs(out_dir, exist_ok=True)
    doc.save(output_docx)
    return os.path.abspath(output_docx)

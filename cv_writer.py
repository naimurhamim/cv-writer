"""
cv_writer.py
============
Rebuilds the entire CV document from a structured JSON data model,
preserving the visual style of the original template (fonts, numbering,
heading borders, tab stops, hyperlink styling).

Top-level data shape:

    {
      "header": {
        "name": "MD NAIMUR RASHID",
        "tagline": "IoT & Robotics Engineering | AI • ...",
        "contact_items": [
          {"text": "+8801860594639"},
          {"text": "naimur0001@std.uftb.ac.bd",
           "link": "mailto:naimur0001@std.uftb.ac.bd"},
          {"text": "LinkedIn", "link": "https://...", "style": "hyperlink"},
          {"text": "Portfolio", "link": "https://...", "style": "hyperlink"},
          {"text": "Gazipur, Bangladesh"}
        ]
      },
      "sections": [
        {"type": "text", "title": "SUMMARY", "body": "..."},
        {"type": "skills", "title": "TECHNICAL SKILLS",
         "rows": [{"label": "Languages", "content": "Python, ..."}]},
        {"type": "entries", "title": "PROJECTS",
         "entries": [{
           "name": "...", "duration": "...", "subtitle": "...",
           "link": "...", "bullets": ["..."]
         }],
         "trailing_line": {"label": "Other", "items": ["..."]}
        },
        {"type": "bullet_list", "title": "CERTIFICATIONS",
         "items": [{"title": "...", "meta": "...", "link": "..."}]},
        {"type": "education", "title": "EDUCATION",
         "entries": [{"name": "...", "right": "...",
                       "subtitle": "...", "right_sub": "..."}]},
        {"type": "inline_list", "title": "LANGUAGES",
         "items": [{"bold": "Bengali", "rest": " (Native)"}]},
        {"type": "reference", "title": "REFERENCE",
         "name": "...", "rest": "...", "details": "..."}
      ]
    }
"""
from __future__ import annotations

import os
from typing import Iterable

from docx import Document
from docx.oxml.ns import qn
from lxml import etree

W_NS = "http://schemas.openxmlformats.org/wordprocessingml/2006/main"
R_NS = "http://schemas.openxmlformats.org/officeDocument/2006/relationships"
HYPERLINK_RTYPE = (
    "http://schemas.openxmlformats.org/officeDocument/2006/relationships/hyperlink"
)


def _w(tag: str) -> str:
    return f"{{{W_NS}}}{tag}"


# ---------------------------------------------------------------------------
# Low-level run / paragraph builders
# ---------------------------------------------------------------------------

def _make_run(text: str, *, bold: bool = False, color: str | None = "000000",
              size_pt: float | None = None, preserve_space: bool = False,
              underline: bool = False) -> etree._Element:
    r = etree.Element(_w("r"))
    rpr = etree.SubElement(r, _w("rPr"))
    if bold:
        etree.SubElement(rpr, _w("b"))
        etree.SubElement(rpr, _w("bCs"))
    if color:
        etree.SubElement(rpr, _w("color"), {_w("val"): color})
    if size_pt is not None:
        half = str(int(size_pt * 2))
        etree.SubElement(rpr, _w("sz"), {_w("val"): half})
        etree.SubElement(rpr, _w("szCs"), {_w("val"): half})
    if underline:
        etree.SubElement(rpr, _w("u"), {_w("val"): "single"})
    if len(rpr) == 0:
        r.remove(rpr)
    t = etree.SubElement(r, _w("t"))
    if preserve_space:
        t.set("{http://www.w3.org/XML/1998/namespace}space", "preserve")
    t.text = text
    return r


def _make_tab_run() -> etree._Element:
    r = etree.Element(_w("r"))
    etree.SubElement(r, _w("tab"))
    return r


def _make_hyperlink(rid: str, children: list[etree._Element]) -> etree._Element:
    h = etree.Element(_w("hyperlink"))
    h.set(f"{{{R_NS}}}id", rid)
    h.set(_w("history"), "1")
    for child in children:
        h.append(child)
    return h


def _add_hyperlink_rel(doc: Document, url: str) -> str:
    return doc.part.relate_to(url, HYPERLINK_RTYPE, is_external=True)


def _new_paragraph(pPr_xml: str) -> etree._Element:
    p = etree.Element(_w("p"))
    p.append(etree.fromstring(pPr_xml))
    return p


# ---------------------------------------------------------------------------
# Paragraph-property templates (mirrors the original CV exactly)
# ---------------------------------------------------------------------------

PPR_NAME = f"""
<w:pPr xmlns:w="{W_NS}">
  <w:spacing w:after="40"/>
  <w:jc w:val="center"/>
</w:pPr>
""".strip()

PPR_TAGLINE = f"""
<w:pPr xmlns:w="{W_NS}">
  <w:spacing w:after="50"/>
  <w:jc w:val="center"/>
</w:pPr>
""".strip()

PPR_CONTACT = f"""
<w:pPr xmlns:w="{W_NS}">
  <w:spacing w:after="60"/>
  <w:jc w:val="center"/>
</w:pPr>
""".strip()

PPR_HEADING = f"""
<w:pPr xmlns:w="{W_NS}">
  <w:pBdr>
    <w:bottom w:val="single" w:sz="6" w:space="2" w:color="000000"/>
  </w:pBdr>
  <w:spacing w:before="180" w:after="60"/>
</w:pPr>
""".strip()

PPR_BODY = f"""
<w:pPr xmlns:w="{W_NS}">
  <w:spacing w:before="60" w:line="280" w:lineRule="auto"/>
</w:pPr>
""".strip()

PPR_SKILL = f"""
<w:pPr xmlns:w="{W_NS}">
  <w:spacing w:before="60" w:after="30"/>
</w:pPr>
""".strip()

PPR_TITLE_TAB = f"""
<w:pPr xmlns:w="{W_NS}">
  <w:tabs>
    <w:tab w:val="right" w:pos="10224"/>
  </w:tabs>
  <w:spacing w:before="140" w:after="30"/>
</w:pPr>
""".strip()

PPR_SUB_TAB = f"""
<w:pPr xmlns:w="{W_NS}">
  <w:tabs>
    <w:tab w:val="right" w:pos="10224"/>
  </w:tabs>
  <w:spacing w:after="40"/>
</w:pPr>
""".strip()

PPR_BULLET = f"""
<w:pPr xmlns:w="{W_NS}">
  <w:pStyle w:val="ListParagraph"/>
  <w:numPr>
    <w:ilvl w:val="0"/>
    <w:numId w:val="2"/>
  </w:numPr>
  <w:spacing w:before="30" w:after="30" w:line="268" w:lineRule="auto"/>
</w:pPr>
""".strip()

PPR_INLINE_LIST = f"""
<w:pPr xmlns:w="{W_NS}">
  <w:spacing w:before="60"/>
</w:pPr>
""".strip()

PPR_REF_NAME = f"""
<w:pPr xmlns:w="{W_NS}">
  <w:spacing w:before="60" w:after="20"/>
</w:pPr>
""".strip()

# Subsequent reference names use a small "before" gap to separate from previous block
PPR_REF_NAME_NEXT = f"""
<w:pPr xmlns:w="{W_NS}">
  <w:spacing w:before="160" w:after="20"/>
</w:pPr>
""".strip()

PPR_REF_DETAILS = f"""
<w:pPr xmlns:w="{W_NS}">
  <w:spacing w:line="276" w:lineRule="auto"/>
</w:pPr>
""".strip()

PPR_BLANK = f"""
<w:pPr xmlns:w="{W_NS}">
  <w:spacing w:after="60"/>
</w:pPr>
""".strip()


# ---------------------------------------------------------------------------
# High-level paragraph builders
# ---------------------------------------------------------------------------

def _p_name(text: str) -> etree._Element:
    p = _new_paragraph(PPR_NAME)
    p.append(_make_run(text, bold=True, size_pt=16))
    return p


def _p_tagline(text: str) -> etree._Element:
    p = _new_paragraph(PPR_TAGLINE)
    p.append(_make_run(text))
    return p


def _p_contact(doc: Document, items: list[dict]) -> etree._Element:
    """Items: [{text, link?, style?}]. style 'hyperlink' -> blue underlined."""
    p = _new_paragraph(PPR_CONTACT)
    sep = "  |  "
    for i, item in enumerate(items):
        text = item.get("text", "").strip()
        if not text:
            continue
        link = (item.get("link") or "").strip()
        style = item.get("style", "")  # 'hyperlink' for blue
        if i > 0:
            p.append(_make_run(sep, color="000000", size_pt=10,
                               preserve_space=True))
        if link:
            rid = _add_hyperlink_rel(doc, link)
            inner = []
            if style == "hyperlink":
                # Blue underlined like template's LinkedIn/Portfolio
                inner.append(_make_run(text, color="0563C1", underline=True,
                                       size_pt=10))
            else:
                inner.append(_make_run(text, color=None, size_pt=10))
            p.append(_make_hyperlink(rid, inner))
        else:
            p.append(_make_run(text, color="000000", size_pt=10))
    return p


def _p_heading(text: str) -> etree._Element:
    p = _new_paragraph(PPR_HEADING)
    p.append(_make_run(text, bold=True, size_pt=11))
    return p


def _p_body(text: str) -> etree._Element:
    p = _new_paragraph(PPR_BODY)
    p.append(_make_run(text))
    return p


def _p_skill(label: str, content: str) -> etree._Element:
    p = _new_paragraph(PPR_SKILL)
    if label:
        p.append(_make_run(f"{label}:", bold=True))
    if content:
        p.append(_make_run(f"  {content}", preserve_space=True))
    return p


def _p_entry_title(doc: Document, name: str, right: str,
                   link: str | None = None, link_label: str = "",
                   name_bold: bool = True) -> etree._Element:
    p = _new_paragraph(PPR_TITLE_TAB)
    if link and link_label:
        # Plain bold title + a hyperlinked "[label]" right after, mirroring the
        # certifications "[verify]" treatment.
        p.append(_make_run(name, bold=name_bold))
        p.append(_make_run("  ", preserve_space=True))
        rid = _add_hyperlink_rel(doc, link)
        children = [
            _make_run("[", color=None),
            _make_run(link_label, color="0070C0"),
            _make_run("]", color=None),
        ]
        p.append(_make_hyperlink(rid, children))
    elif link:
        # Backward-compat: no label provided, fall back to making the title
        # itself the hyperlink.
        rid = _add_hyperlink_rel(doc, link)
        run = _make_run(name, bold=name_bold, color="0563C1", underline=True)
        p.append(_make_hyperlink(rid, [run]))
    else:
        p.append(_make_run(name, bold=name_bold))
    p.append(_make_tab_run())
    if right:
        p.append(_make_run(right))
    return p


def _p_entry_sub(left: str, right: str = "", left_bold: bool = False) -> etree._Element:
    p = _new_paragraph(PPR_SUB_TAB)
    if left:
        p.append(_make_run(left, bold=left_bold))
    if right:
        p.append(_make_tab_run())
        p.append(_make_run(right))
    return p


def _p_bullet(text: str) -> etree._Element:
    p = _new_paragraph(PPR_BULLET)
    p.append(_make_run(text))
    return p


def _p_other_line(label: str, items: list[str]) -> etree._Element:
    p = _new_paragraph(PPR_SUB_TAB)
    p.append(_make_run(f"{label}:  ", bold=True, preserve_space=True))
    p.append(_make_run("  |  ".join(items), preserve_space=True))
    return p


def _p_cert(doc: Document, title: str, meta: str,
            link: str | None) -> etree._Element:
    p = _new_paragraph(PPR_BULLET)
    p.append(_make_run(title, bold=True))
    if meta:
        p.append(_make_run(f" — {meta}  ", preserve_space=True))
    if link:
        rid = _add_hyperlink_rel(doc, link)
        children = [
            _make_run("[", color=None),
            _make_run("verify", color="0070C0"),
            _make_run("]", color=None),
        ]
        p.append(_make_hyperlink(rid, children))
    return p


def _p_inline_list(items: list[dict]) -> etree._Element:
    """Items: [{bold, rest}], joined by '  |  '."""
    p = _new_paragraph(PPR_INLINE_LIST)
    sep = "  |  "
    for i, it in enumerate(items):
        bold = (it.get("bold") or "").strip()
        rest = it.get("rest") or ""
        if not bold and not rest:
            continue
        if i > 0:
            # Append separator to the previous "rest" by adding a separate run
            p.append(_make_run(sep, preserve_space=True))
        if bold:
            p.append(_make_run(bold, bold=True))
        if rest:
            p.append(_make_run(rest, preserve_space=True))
    return p


def _p_reference_name(doc: Document, name: str, rest: str,
                      first: bool = True) -> etree._Element:
    p = _new_paragraph(PPR_REF_NAME if first else PPR_REF_NAME_NEXT)
    if name:
        p.append(_make_run(name, bold=True))
    if rest:
        p.append(_make_run(rest, preserve_space=True))
    return p


def _p_reference_details(text: str) -> etree._Element:
    p = _new_paragraph(PPR_REF_DETAILS)
    p.append(_make_run(text))
    return p


def _p_blank() -> etree._Element:
    return _new_paragraph(PPR_BLANK)


# ---------------------------------------------------------------------------
# Document assembly
# ---------------------------------------------------------------------------

def _strip_body(doc: Document) -> etree._Element:
    """Remove every paragraph from the body, keeping sectPr at the end."""
    body = doc.element.body
    for p in list(body):
        if p.tag == _w("p"):
            body.remove(p)
    return body


def build_cv(template_path: str, output_docx: str, data: dict) -> str:
    """Build the entire CV from `data` and save to output_docx."""
    doc = Document(template_path)
    body = _strip_body(doc)

    # Find sectPr (page setup) – we keep it as the last child of body
    sectPr = body.find(_w("sectPr"))

    paragraphs: list[etree._Element] = []

    # ---- Header ----
    header = data.get("header", {})
    if header.get("name"):
        paragraphs.append(_p_name(header["name"]))
    if header.get("tagline"):
        paragraphs.append(_p_tagline(header["tagline"]))
    contact = header.get("contact_items") or []
    if contact:
        paragraphs.append(_p_contact(doc, contact))

    # ---- Sections ----
    for sec in data.get("sections", []):
        # Section-level visibility: skip the whole section if visible==False
        if sec.get("visible") is False:
            continue

        kind = sec.get("type")
        title = sec.get("title", "").strip()
        if title:
            paragraphs.append(_p_heading(title))

        if kind == "text":
            body_txt = (sec.get("body") or "").strip()
            if body_txt:
                paragraphs.append(_p_body(body_txt))

        elif kind == "skills":
            for row in sec.get("rows", []):
                if row.get("visible") is False:
                    continue
                paragraphs.append(_p_skill(row.get("label", ""),
                                           row.get("content", "")))

        elif kind == "entries":
            for ent in sec.get("entries", []):
                if ent.get("visible") is False:
                    continue
                paragraphs.append(_p_entry_title(
                    doc, ent.get("name", ""), ent.get("duration", ""),
                    link=ent.get("link") or None,
                    link_label=ent.get("link_label", ""),
                ))
                if (ent.get("subtitle") or "").strip():
                    paragraphs.append(_p_entry_sub(ent["subtitle"]))
                for b in ent.get("bullets", []):
                    if b.strip():
                        paragraphs.append(_p_bullet(b.strip()))
            tl = sec.get("trailing_line") or {}
            tl_items = [s for s in (tl.get("items") or []) if s.strip()]
            if tl_items:
                paragraphs.append(_p_other_line(tl.get("label", "Other"),
                                                tl_items))

        elif kind == "bullet_list":
            for it in sec.get("items", []):
                if it.get("visible") is False:
                    continue
                paragraphs.append(_p_cert(doc, it.get("title", ""),
                                          it.get("meta", ""),
                                          it.get("link") or None))

        elif kind == "education":
            entries = [e for e in sec.get("entries", []) if e.get("visible") is not False]
            for i, ent in enumerate(entries):
                paragraphs.append(_p_entry_title(
                    doc, ent.get("name", ""), ent.get("right", ""),
                    link=ent.get("link") or None,
                ))
                sub_left = ent.get("subtitle") or ""
                sub_right = ent.get("right_sub") or ""
                if sub_left or sub_right:
                    paragraphs.append(_p_entry_sub(sub_left, sub_right))
                if i < len(entries) - 1:
                    paragraphs.append(_p_blank())

        elif kind == "inline_list":
            items = [it for it in (sec.get("items") or []) if it.get("visible") is not False]
            if items:
                paragraphs.append(_p_inline_list(items))

        elif kind == "reference":
            raw_items = sec.get("items")
            if not raw_items:
                legacy = {
                    "name": sec.get("name", ""),
                    "rest": sec.get("rest", ""),
                    "details": sec.get("details", ""),
                }
                if any((legacy["name"], legacy["rest"], legacy["details"])):
                    raw_items = [legacy]
                else:
                    raw_items = []
            items = [r for r in raw_items if r.get("visible") is not False]
            first_ref = True
            for ref in items:
                paragraphs.append(_p_reference_name(
                    doc, ref.get("name", ""), ref.get("rest", ""),
                    first=first_ref,
                ))
                first_ref = False
                details = (ref.get("details") or "").strip()
                if details:
                    paragraphs.append(_p_reference_details(details))

        elif kind == "raw_paragraph":
            text = (sec.get("body") or "").strip()
            if text:
                paragraphs.append(_p_body(text))

        else:
            # Unknown type – render title only
            pass

    # Insert paragraphs before sectPr
    for p in paragraphs:
        if sectPr is not None:
            sectPr.addprevious(p)
        else:
            body.append(p)

    os.makedirs(os.path.dirname(os.path.abspath(output_docx)), exist_ok=True)
    doc.save(output_docx)
    return os.path.abspath(output_docx)


def docx_to_pdf(docx_path: str, pdf_path: str) -> str:
    """Convert docx to pdf using docx2pdf.

    Initializes COM in the current (worker) thread because docx2pdf drives
    Microsoft Word over COM and Flask request handlers run on non-main threads
    where COM is not initialized by default.
    """
    import pythoncom
    pythoncom.CoInitialize()
    try:
        from docx2pdf import convert
        convert(docx_path, pdf_path)
    finally:
        pythoncom.CoUninitialize()
    return os.path.abspath(pdf_path)


# ---------------------------------------------------------------------------
# Default data – mirrors the original CV exactly. Used when JSON is absent.
# ---------------------------------------------------------------------------

def default_data() -> dict:
    return {
        "header": {
            "name": "MD NAIMUR RASHID",
            "tagline": "IoT & Robotics Engineering | AI \u2022 Edge Computing \u2022 Cybersecurity",
            "contact_items": [
                {"text": "+8801860594639"},
                {"text": "naimur0001@std.uftb.ac.bd",
                 "link": "mailto:naimur0001@std.uftb.ac.bd"},
                {"text": "LinkedIn",
                 "link": "https://www.linkedin.com/in/md-naimur-rashid",
                 "style": "hyperlink"},
                {"text": "Portfolio",
                 "link": "https://naimurhamim.github.io/portfolio-of-naimur/",
                 "style": "hyperlink"},
                {"text": "Gazipur, Bangladesh"},
            ],
        },
        "sections": [
            {
                "type": "text",
                "title": "SUMMARY",
                "body": ("Final-year IoT and Robotics Engineering student with hands-on "
                         "experience building AI-driven embedded systems, autonomous robots, "
                         "and real-time surveillance solutions. Proficient in Python, C++, "
                         "YOLO-based object detection, edge AI deployment on Raspberry Pi, "
                         "and IoT platform integration. Holds Google Cybersecurity and Cisco "
                         "CCNA certifications. Seeking an internship or junior role in AI, "
                         "IoT, or embedded systems engineering to contribute to innovative, "
                         "real-world products."),
            },
            {
                "type": "skills",
                "title": "TECHNICAL SKILLS",
                "rows": [
                    {"label": "Languages",
                     "content": "Python, C, C++, Java, C#"},
                    {"label": "AI & Computer Vision",
                     "content": "YOLO (object detection), CNN (image classification), OpenCV, TensorFlow (basics), NLP, SpeechRecognition"},
                    {"label": "Embedded & IoT",
                     "content": "Raspberry Pi, Arduino, ESP32, NodeMCU (ESP8266), Firebase, ThingSpeak, UAV/Drone integration"},
                    {"label": "Networking & Security",
                     "content": "OSI model, IPv4/IPv6, VLANs, ACLs, threat detection, incident response, Cisco Packet Tracer, Wireshark"},
                    {"label": "Tools & Platforms",
                     "content": "Git, GitHub, VS Code, Linux (basics), MS Office Suite, Telegram Bot API"},
                    {"label": "Other",
                     "content": "Circuit design, prototyping, debugging, Agile methodology, public speaking"},
                ],
            },
            {
                "type": "entries",
                "title": "PROJECTS",
                "entries": [
                    {
                        "name": "AI-Driven Autonomous Aerial Surveillance System",
                        "duration": "April 2025 \u2013 April 2026",
                        "subtitle": "University of Frontier Technology, Bangladesh",
                        "link": "",
                        "bullets": [
                            "Built a UAV-mounted real-time multi-threat detection system using deep learning; models detect fire/smoke, traffic accidents, weapons, and violent activity simultaneously from live drone video feed.",
                            "Deployed YOLO-based object detection and a CNN violence classifier entirely on a Raspberry Pi edge device, eliminating cloud dependency and achieving real-time inference at the edge.",
                            "Engineered a Telegram Bot alert pipeline with multi-frame temporal validation to suppress false positives; confirmed threats trigger instant push notifications with captured evidence frames.",
                            "Designed a lightweight, modular detection pipeline in Python/OpenCV enabling easy swap of detection models without changes to the alert or capture subsystems.",
                        ],
                    },
                    {
                        "name": "Algora AI \u2013 Python Voice Assistant",
                        "duration": "Aug 2024 \u2013 Dec 2024",
                        "subtitle": "University of Frontier Technology, Bangladesh",
                        "link": "",
                        "bullets": [
                            "Developed a voice-controlled AI assistant using Python, SpeechRecognition, and pyttsx3 with NLP-based intent parsing to automate tasks such as app launching, news fetching, and file management.",
                            "Architected modular codebase designed for extension into smart home and IoT control environments.",
                        ],
                    },
                    {
                        "name": "RaiMon OS \u2013 Lightweight Custom Operating System",
                        "duration": "Feb 2025 \u2013 Aug 2025",
                        "subtitle": "University of Frontier Technology, Bangladesh",
                        "link": "",
                        "bullets": [
                            "Co-developed a mini OS from scratch in C# with core utilities \u2014 file manager, terminal emulator, system monitor, and calculator \u2014 using Agile sprints for iterative delivery.",
                            "Optimized for low resource footprint, demonstrating understanding of OS-level memory and process management concepts.",
                        ],
                    },
                    {
                        "name": "Autonomous Fire-Fighting Robot",
                        "duration": "Feb 2025 \u2013 Aug 2025",
                        "subtitle": "University of Frontier Technology, Bangladesh",
                        "link": "",
                        "bullets": [
                            "Engineered an autonomous robot using Arduino Uno and flame sensors to detect and extinguish fires within a 1-meter range in under 5 seconds, with NodeMCU (ESP8266) sending real-time Telegram alerts.",
                            "Integrated servo motor, water pump, and mobile chassis for precise directional suppression, and implemented C++ motor control logic for autonomous navigation toward the fire source.",
                        ],
                    },
                    {
                        "name": "Smart Vacuum Cleaner Robot",
                        "duration": "Aug 2024 \u2013 Dec 2024",
                        "subtitle": "University of Frontier Technology, Bangladesh",
                        "link": "",
                        "bullets": [
                            "Built a tri-mode cleaning robot supporting autonomous obstacle avoidance (ultrasonic sensors), Bluetooth remote control, and Google Assistant voice commands via NodeMCU cloud integration.",
                        ],
                    },
                    {
                        "name": "Solar-Powered Smart Plant Care System",
                        "duration": "Jan 2024 \u2013 May 2024",
                        "subtitle": "University of Frontier Technology, Bangladesh",
                        "link": "",
                        "bullets": [
                            "Designed an IoT system automating plant watering based on soil moisture sensor data, with solar panel tracking and temperature/humidity monitoring for sustainable, off-grid operation.",
                        ],
                    },
                    {
                        "name": "Smart Goggles for the Visually Impaired",
                        "duration": "Jan 2024 \u2013 May 2024",
                        "subtitle": "University of Frontier Technology, Bangladesh",
                        "link": "",
                        "bullets": [
                            "Created assistive wearable using ESP32-CAM and ultrasonic sensors for real-time obstacle detection; alerts user via buzzer, combining embedded systems and computer vision for accessibility.",
                        ],
                    },
                ],
                "trailing_line": {
                    "label": "Other",
                    "items": [
                        "Line Following Robot (Arduino + IR sensors)",
                        "Remote Patient Health Monitor (wireless vitals prototype)",
                    ],
                },
            },
            {
                "type": "bullet_list",
                "title": "CERTIFICATIONS",
                "items": [
                    {"title": "Google Cybersecurity Professional Certificate V2",
                     "meta": "Coursera, Oct 2025",
                     "link": "https://www.credly.com/badges/e521680f-9192-4880-8459-b26cb2e3d359/linked_in_profile"},
                    {"title": "CCNA: Introduction to Networks",
                     "meta": "Cisco Networking Academy, Sep 2025",
                     "link": "https://www.credly.com/badges/a446cee7-17d6-4827-b74e-e893d7ef01ad/linked_in_profile"},
                    {"title": "Introduction to Cloud Computing",
                     "meta": "Coursera, Sep 2025",
                     "link": "https://www.credly.com/badges/e9922974-fa6a-4a85-8e23-885f76aa6e20/linked_in_profile"},
                    {"title": "Job Ready (99th percentile)",
                     "meta": "Wadhwani Foundation",
                     "link": "https://web.certificate.wfglobal.org/en/certificate?certificateId=653a4e14167292d0fadb0150"},
                    {"title": "CCNA: Switching, Routing & Wireless Essentials",
                     "meta": "Cisco Networking Academy, Dec 2025",
                     "link": "https://www.credly.com/badges/dc18a3a3-a03f-4d7e-b883-0da2756b9988/public_url"},
                    {"title": "CCNA: Enterprise Networking, Security & Automation",
                     "meta": "Cisco Networking Academy, Feb 2026",
                     "link": "https://www.credly.com/badges/955b0d97-d6fa-49b2-9531-cc11ee01d223/public_url"},
                    {"title": "Introduction to Cybersecurity Careers",
                     "meta": "IBM, Coursera, Oct 2025",
                     "link": "https://www.credly.com/badges/71e03ffb-f7d9-46f7-ba7a-816168fde4eb/public_url"},
                    {"title": "Cybersecurity Essentials",
                     "meta": "IBM, Coursera, Oct 2025",
                     "link": "https://www.credly.com/badges/ed82e90d-33d7-4cf5-aae3-b1216a534572/public_url"},
                    {"title": "Intro to Cybersecurity Tools & Cyberattacks V3",
                     "meta": "IBM, Coursera, Oct 2025",
                     "link": "https://www.credly.com/badges/8010fa45-e79c-4a91-97e5-9ffe8595c963/public_url"},
                    {"title": "Network Security & Database Vulnerabilities",
                     "meta": "IBM, Coursera, Oct 2025",
                     "link": "https://www.credly.com/badges/40cec522-ad06-46c2-8c40-6355ed602a86/public_url"},
                    {"title": "Operating Systems: Overview, Administration & Security",
                     "meta": "IBM, Coursera, Oct 2025",
                     "link": "https://www.credly.com/badges/ffa8f84a-47ef-4c9d-9dcb-5ce6327ecf49/public_url"},
                ],
            },
            {
                "type": "education",
                "title": "EDUCATION",
                "entries": [
                    {"name": "B.Sc. in IoT and Robotics Engineering",
                     "right": "Running (Level 4, Term 1)",
                     "subtitle": "University of Frontier Technology, Bangladesh \u2014 Faculty of Cyber Physical System Engineering",
                     "right_sub": "CGPA: 3.15 / 4.00", "link": ""},
                    {"name": "Higher School Certificate (HSC) \u2014 Science",
                     "right": "2021",
                     "subtitle": "Cumilla Government City College, Cumilla Board",
                     "right_sub": "GPA: 5.00 / 5.00", "link": ""},
                    {"name": "Secondary School Certificate (SSC) \u2014 Science",
                     "right": "2019",
                     "subtitle": "Ibne Taimia School and College, Cumilla Board",
                     "right_sub": "GPA: 5.00 / 5.00", "link": ""},
                ],
            },
            {
                "type": "inline_list",
                "title": "LANGUAGES",
                "items": [
                    {"bold": "Bengali", "rest": " (Native)"},
                    {"bold": "English", "rest": " (Fluent)"},
                    {"bold": "Hindi",   "rest": " (Fluent)"},
                ],
            },
            {
                "type": "reference",
                "title": "REFERENCE",
                "items": [
                    {
                        "name": "MD Toukir Ahmed",
                        "rest": " \u2014 Assistant Professor, University of Frontier Technology, Bangladesh",
                        "details": "Cell: +8801738039128  |  Email: toukir0001@uftb.ac.bd  |  Relation: Course Advisor",
                    }
                ],
            },
        ],
    }

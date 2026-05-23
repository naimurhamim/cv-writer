# CV Updater

A small Flask web app that lets you maintain a single source of truth for
your CV and export it in two layouts at once — a **modern** design (CV1)
and the classic **old-style** layout (CV2) with profile photo + signature —
both as DOCX and PDF.

> Built with care by **MD Naimur Rashid**
> [LinkedIn](https://www.linkedin.com/in/md-naimur-rashid) · [Portfolio](https://naimurhamim.github.io/portfolio-of-naimur/)

![Python](https://img.shields.io/badge/Python-3.10-blue)
![Flask](https://img.shields.io/badge/Flask-3.0-lightgrey)
![Platform](https://img.shields.io/badge/Platform-Windows-blue)
![License](https://img.shields.io/badge/License-MIT-green)

---

## Features

- **Single form, two layouts.** Edit once; export both modern and classic CVs.
- **Add / remove / reorder full sections** of any type:
  - Paragraph (Summary)
  - Skills (label + content rows)
  - Entries with bullets (Projects), with optional `[github]`-style hyperlinks
  - Bullet list with verify links (Certifications)
  - Education (numbered, with Institute / Year / Result)
  - Inline list (Languages)
  - Reference (multi-reference list with auto count `(n)`)
- **Profile photo + signature** uploads — used only by the classic layout.
- **Custom export filename + folder**; existing files overwrite cleanly.
- **Choose CV1, CV2, or both. Choose DOCX, PDF, or both.**
- **Persistent.** All edits live in `data/cv_data.json` and survive restarts.
- **Auto-saves.** Press `Ctrl+S` or the Save button. Or just click Export — it saves first.
- **One-click double-click app.** No console, no Python ceremony.

## Quick start

The easiest path:

1. Clone or download this repo.
2. Install the four packages it needs:
   ```cmd
   python -m pip install -r requirements.txt
   ```
3. Double-click **`CV Updater.bat`**.
   - Browser auto-opens at `http://127.0.0.1:5000`
   - Edit your CV, click **⬇️ Export…**, pick CV1 / CV2 / both
4. When done, click **Quit app** in the page footer.

For a standalone **`CV Updater.exe`** you can pin to your taskbar, see
[`SETUP_GUIDE.md`](SETUP_GUIDE.md).

## Requirements

- Windows + Python 3.10
- Microsoft Word (only for PDF export — DOCX export works without it)
- Packages auto-installed via `pip install -r requirements.txt`:
  - `Flask`, `python-docx`, `docx2pdf`, `pywin32`

## Project layout

```
CV-Writer/
├── app.py                    Flask routes
├── cv_writer.py              CV1 (modern) DOCX builder
├── cv2_writer.py             CV2 (classic) DOCX builder
├── launcher.py               Double-click entry point (auto opens browser)
├── CV_Naimur_Rashid.docx     Style template (read-only by the app)
├── CV Updater.bat            Friendly launcher
├── CV Updater (silent).vbs   Same launcher with no console window
├── run.bat                   Original developer-style launcher
├── build_exe.bat             Builds dist/CV Updater.exe via PyInstaller
├── requirements.txt
├── README.md                 ← you are here
├── SETUP_GUIDE.md            How to make it a proper desktop app
├── LICENSE                   MIT
├── templates/index.html
└── static/{style.css, app.js}
```

On first launch the app creates `data/` (your edits + uploaded images)
and `output/` (generated DOCX/PDF files) right next to itself.

## Screenshots

Open the app at `http://127.0.0.1:5000` and you'll see:
- A header section for name, tagline, and contact items
- A scrollable list of CV sections you can add/remove/reorder
- A CV2 images panel for photo + signature uploads
- An export modal where you pick filename, folder, CV style, and format

## How CV1 and CV2 differ

|   | **CV1 (modern)** | **CV2 (classic)** |
|---|---|---|
| Header | Centered name → tagline → contact line | "CURRICULUM VITAE" title → name → contact + photo table |
| Section headings | Bordered horizontal rule | Bordered horizontal rule |
| Projects | "Title \t Duration", subtitle, bulleted points | "• Title", italic "Duration \| Subtitle", sub-bullets |
| Education | Compact two-line layout | Numbered with Institute / Year / Result labels |
| Certifications | "**Title** — meta [verify]" | "• **Title**, meta (verify Link)" |
| Languages | Inline "Bengali (Native) \| English (Fluent)" | "• Bengali – Native" (one per line) |
| Photo / signature | Ignored | Photo at top right, signature + declaration at bottom |

## License

[MIT](LICENSE) © 2026 MD Naimur Rashid

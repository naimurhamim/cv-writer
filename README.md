```
   ██████╗██╗   ██╗    ██╗   ██╗██████╗ ██████╗  █████╗ ████████╗███████╗██████╗
  ██╔════╝██║   ██║    ██║   ██║██╔══██╗██╔══██╗██╔══██╗╚══██╔══╝██╔════╝██╔══██╗
  ██║     ██║   ██║    ██║   ██║██████╔╝██║  ██║███████║   ██║   █████╗  ██████╔╝
  ██║     ╚██╗ ██╔╝    ██║   ██║██╔═══╝ ██║  ██║██╔══██║   ██║   ██╔══╝  ██╔══██╗
  ╚██████╗ ╚████╔╝     ╚██████╔╝██║     ██████╔╝██║  ██║   ██║   ███████╗██║  ██║
   ╚═════╝  ╚═══╝       ╚═════╝ ╚═╝     ╚═════╝ ╚═╝  ╚═╝   ╚═╝   ╚══════╝╚═╝  ╚═╝
```

# 📝 CV Updater

### *Maintain one source of truth · export two beautiful CV layouts in one click*

> **A Flask-powered local web app that lets you edit every section of your CV in a single form, then exports both a Modern and a Classic layout — as DOCX and PDF — pixel-aligned with a Word template.**
> Stop maintaining two CV files in two formats. Edit once, export both, never break style consistency again.

[![Made by](https://img.shields.io/badge/Made%20by-MD%20Naimur%20Rashid-2d6ff0?style=flat-square)](https://github.com/naimurhamim)
[![Year](https://img.shields.io/badge/Year-2026-2d6ff0?style=flat-square)](#)
[![License](https://img.shields.io/badge/License-MIT-green?style=flat-square)](LICENSE)
[![Platform](https://img.shields.io/badge/Platform-Windows-blue?style=flat-square)](#)
[![Python](https://img.shields.io/badge/Python-3.10-yellow?style=flat-square)](#)
[![Flask](https://img.shields.io/badge/Flask-3.0-lightgrey?style=flat-square)](#)

---

## 🚀 Why this exists

Most people maintain **two CVs** — a sleek modern one for tech roles and a classic, formal one for traditional applications. Every time you finish a project, get a certification, or move a section around, you have to update **both files**. They drift out of sync. Fonts get inconsistent. Spacing breaks.

**CV Updater** fixes that. One web form. One JSON file. **Two perfectly-formatted CV exports** every time you click Export.

---

## 📸 Screenshots

> Drop your screenshots into a `screenshots/` folder and link them here.

### 🏠 1. Main Editor — Single Form, Both Layouts

> The dashboard opens in your browser at `http://127.0.0.1:5000`. The top bar holds **Save**, **Export**, and **Reset** actions. Below it, every part of your CV is editable in modular panels — **Header**, **Sections** (Summary / Skills / Projects / Certifications / Education / Languages / Reference), and **CV2 Images**.
>
> Add, remove, and reorder full sections with one click. Every entry inside a section can also be reordered with ▲▼ buttons or removed with ✕.

### ✍️ 2. Section Editor — Projects with Hyperlinks

> Each project gets its own card: **Title**, **Right side (duration)**, **Subtitle**, **Link label**, **Link (URL)**, and **Bullets**.
> When you fill in both a label and a URL, a clickable `[github]`-style hyperlink renders next to the project title in the exported DOCX/PDF — exactly like the cert `[verify]` link convention.

### 📤 3. Export Modal — Pick Layout & Format

> Click **⬇️ Export…** and a modal appears asking:
> - **Filename** (auto-filled as `CVof_<your_name>`)
> - **Save in folder** (blank = default `output/`)
> - **Generate**: ☑ CV1 (modern) · ☐ CV2 (classic, with photo + signature)
> - **Format**: ☑ DOCX · ☑ PDF
>
> Generating both CVs at once produces `_cv1` and `_cv2` suffixed files. Existing files overwrite cleanly — no timestamp clutter.

### 📄 4. CV1 — Modern Layout (Template-driven)

> Compact, scannable design. Right-aligned tab stops for durations and CGPAs. Bordered section headings. Project bullets sit in a tight visual rhythm. Designed to fit a strong technical CV on **a single page** when possible.

### 📰 5. CV2 — Classic Layout (Old-style with Photo + Signature)

> The traditional format — `CURRICULUM VITAE` title, name, contact block on the left, profile photo on the right, numbered education with `Institute:` / `Passing Year:` / `Result:` labels, signature image and typed name at the bottom above a declaration paragraph. Same content, different presentation.

---

## ✨ Features

| Feature | Description |
|---|---|
| 🧱 **Modular Section Editor** | Add / remove / reorder paragraphs, skills, project entries, certifications, education, languages, and references — all from one form |
| 🔗 **Project Hyperlinks** | Add `[github]`, `[demo]`, `[live]` style clickable labels next to any project title |
| 📑 **Two CV Layouts** | Modern (CV1) and Classic (CV2) generated from the same data, no duplicate editing |
| 🖼️ **Photo & Signature Upload** | Profile photo + signature images render only on the Classic CV |
| 💾 **Auto-Save** | All edits persist to `data/cv_data.json` instantly. `Ctrl+S` for explicit save |
| 📂 **Custom Output Path** | Pick any folder on your machine for exports, or use the default `output/` |
| 📄 **DOCX + PDF** | Both formats generated in one click. PDF uses MS Word in the background for perfect rendering |
| 🔁 **Overwrite Strategy** | Same filename overwrites — no accidental clutter of dated CV copies |
| 🎨 **Polished Dark UI** | Soft gradients, smooth animations, focus rings, toast feedback |
| 🪟 **Native Windows App Feel** | Double-click `CV Updater.bat` or build a single-file `.exe` — pin to taskbar/Start |
| 🔌 **One-Click Quit** | Stop the local server from inside the page footer |
| 🧹 **Reset to Defaults** | Wipe local edits and start fresh from the original CV content |

---

## 🛠️ Tech Stack

| Component | Technology |
|---|---|
| Backend | Flask 3.0 |
| DOCX Generation | python-docx (low-level WordprocessingML) |
| PDF Conversion | docx2pdf (drives Microsoft Word via COM) |
| Frontend | HTML5 / CSS3 (custom dark theme) / Vanilla JS |
| Persistence | JSON file (no database needed) |
| Packaging | PyInstaller (single-file `.exe`) |
| COM Bridge | pywin32 (for thread-safe PDF generation) |

---

## 📁 Project Structure

```
CV-Writer/
│
├── 📄 app.py                       # Flask routes & API endpoints
├── 📄 cv_writer.py                 # CV1 (modern) DOCX builder
├── 📄 cv2_writer.py                # CV2 (classic) DOCX builder
├── 📄 launcher.py                  # Double-click entry point + browser open
│
├── 📄 CV_Naimur_Rashid.docx        # Style template (read-only by app)
│
├── 📁 templates/
│   └── index.html                  # Single-page editor UI
│
├── 📁 static/
│   ├── style.css                   # Dark theme + animations
│   ├── app.js                      # Form binding, persistence, export logic
│   └── icon.ico
│
├── 🚀 CV Updater.bat               # Friendly launcher (auto-opens browser)
├── 🤫 CV Updater (silent).vbs      # Same launcher, no console window
├── 🛠️ run.bat                      # Developer-style launcher
├── 📦 build_exe.bat                # Builds dist/CV Updater.exe
│
├── 📋 requirements.txt
├── 📖 README.md                    # ← you are here
├── 📚 SETUP_GUIDE.md               # How to make it a proper desktop app
├── 📜 LICENSE
└── 🚫 .gitignore                   # Excludes data/, output/, build artifacts
```

> On first launch the app creates `data/` (your edits + uploaded images) and `output/` (generated DOCX/PDF) automatically next to itself.

---

## 🚀 Getting Started

### Prerequisites

- Python **3.10+** ([download](https://www.python.org/downloads/))
- **Microsoft Word** (only for PDF export — DOCX export works without it)
- Windows 10 / 11

### 1. Clone the Repository

```bash
git clone https://github.com/naimurhamim/cv-writer.git
cd cv-writer
```

### 2. Install Dependencies

```bash
python -m pip install -r requirements.txt
```

### 3. Run the App

**Easiest way — just double-click:**

```
CV Updater.bat        ← opens browser automatically
```

Or from a terminal:

```bash
python launcher.py
```

Open browser: **http://127.0.0.1:5000** 🚀

### 4. Edit & Export

1. Edit any section in the form. Changes auto-save.
2. Click **⬇️ Export…** in the top bar.
3. Choose **CV1**, **CV2**, or both. Choose **DOCX**, **PDF**, or both.
4. Click **Export**. Files appear in `output/` (or your chosen folder).
5. Click **Quit app** in the footer when done.

---

## 📦 Build a Standalone .exe (optional)

If you want a single-file Windows app you can pin to your taskbar:

```bash
build_exe.bat
```

This creates `dist\CV Updater.exe` (≈15 MB). Move it anywhere — it creates `data/` and `output/` next to itself on first run. **No Python needed on the target machine.**

> See [`SETUP_GUIDE.md`](SETUP_GUIDE.md) for full details, custom icon instructions, and troubleshooting.

---

## ⚙️ How It Works

```
You edit the form  ─→  app.js  ─→  POST /api/data
                                        ↓
                              data/cv_data.json (persistent)
                                        ↓
You click Export  ─→  POST /api/export
                                        ↓
              ┌─────────────┴─────────────┐
              ↓                           ↓
         cv_writer.py               cv2_writer.py
       (modern layout)            (classic layout)
              ↓                           ↓
       output/*_cv1.docx          output/*_cv2.docx
              ↓                           ↓
           docx2pdf                    docx2pdf
              ↓                           ↓
       output/*_cv1.pdf           output/*_cv2.pdf
              ↓                           ↓
              └─────────────┬─────────────┘
                            ↓
                  Browser shows download links
```

The **CV1 builder** opens the original Word template, surgically deletes the existing PROJECTS / CERTIFICATIONS / EDUCATION / LANGUAGES / REFERENCE paragraphs, and rebuilds them from JSON using the exact same `pPr` (paragraph properties), `numId`, tab stops, and hyperlink styling — so the output is byte-identical to a hand-edited template.

The **CV2 builder** generates a fresh document from scratch using the classic layout style — bordered headings, numbered education, italic project meta lines, photo + signature blocks — but reads from the same JSON, so any change you make appears in both CVs immediately.

---

## 🧬 Section Types

| Type | Use For | Example |
|---|---|---|
| `text` | Long-form paragraphs | Summary, Career Objective |
| `skills` | Two-column rows: Label + Content | Languages, AI/CV, Embedded |
| `entries` | Title + duration + subtitle + bullets | Projects, Experience |
| `bullet_list` | Bold title + meta + verify hyperlink | Certifications, Awards |
| `education` | Numbered title + Institute / Year / Result | Education |
| `inline_list` | Bold + plain pairs separated by `\|` | Languages |
| `reference` | Multiple references with auto count | References |

You can add **multiple sections of the same type** (e.g. two separate "Experience" sections), reorder them, or rename their headings.

---

## 🔧 Configuration

| Parameter | Default | Where |
|---|---|---|
| Server port | Auto-pick `5000–5050` | `launcher.py` |
| Bind host | `127.0.0.1` (local only) | `launcher.py` |
| Output folder | `output/` next to the app | Configurable per export in the UI |
| Data file | `data/cv_data.json` | Auto-created on first run |
| Image upload limit | 10 MB | `app.py` (`MAX_CONTENT_LENGTH`) |
| Allowed image types | png, jpg, jpeg, bmp, gif, webp | `app.py` |

---

## 🎨 UI Polish

- 🌌 Subtle ambient gradient background (blue + green hints)
- 🔘 Smooth button hover lift + glow on the primary export button
- 📜 Panel cards fade in on load
- 💎 Title text uses a soft blue gradient
- 🍞 Toast notifications pop with a tasteful scale animation
- 🎯 Inputs darken on hover for better feedback
- 🪶 Smooth scroll on anchor jumps

---

## 📦 requirements.txt

```txt
Flask>=3.0
python-docx>=1.1
docx2pdf>=0.1.8
pywin32>=306
```

That's it. No ML frameworks, no native compilation, no GPU — just four lightweight Python libraries.

---

## 🐛 Troubleshooting

| Problem | Fix |
|---|---|
| `Python is not on PATH` | Install Python 3.10 from python.org and check **Add Python to PATH** in the installer |
| `PDF export failed: CoInitialize…` | Already fixed in the current version. Pull latest. |
| `Cannot write '...docx'. Close the file in Word` | The DOCX is open in Word. Close it and re-export |
| Browser doesn't open | Open `http://127.0.0.1:5000` manually |
| Port already in use | The launcher tries 5000 → 5050. Close previous instances or restart |
| Build hangs / huge .exe | Use `build_exe.bat` which creates an isolated venv to skip heavyweight ML libraries from your global Python |

---

## 🤝 Contributing

1. Fork the repo
2. Create your feature branch: `git checkout -b feature/AmazingFeature`
3. Commit: `git commit -m 'Add AmazingFeature'`
4. Push: `git push origin feature/AmazingFeature`
5. Open a Pull Request

Ideas welcome:
- 🌐 Cross-platform PDF (LibreOffice fallback for Linux/Mac)
- 🎨 Theme switcher (light mode / accent colors)
- 📤 Drag-to-reorder sections via mouse
- 🌍 Multilingual UI (Bengali, Hindi)
- 📄 More CV layout templates

---

## 📄 License

Licensed under the **MIT License** — see [LICENSE](LICENSE) for details.

---

## 👨‍💻 Author

**MD Naimur Rashid**
*IoT & Robotics Engineering · AI · Edge Computing · Cybersecurity*

[![GitHub](https://img.shields.io/badge/GitHub-naimurhamim-181717?style=for-the-badge&logo=github)](https://github.com/naimurhamim)
[![LinkedIn](https://img.shields.io/badge/LinkedIn-md--naimur--rashid-0077B5?style=for-the-badge&logo=linkedin)](https://www.linkedin.com/in/md-naimur-rashid)
[![Portfolio](https://img.shields.io/badge/Portfolio-naimurhamim.github.io-c0392b?style=for-the-badge&logo=googlechrome&logoColor=white)](https://naimurhamim.github.io/portfolio-of-naimur/)

---

*Built with care so you never have to edit two CVs again.*

⭐ **If this saved you from CV-update fatigue, please star the repo!** ⭐

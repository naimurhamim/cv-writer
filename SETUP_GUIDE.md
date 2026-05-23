# CV Updater · Setup Guide

> Built by **MD Naimur Rashid**

This guide shows how to launch the CV Updater app on Windows like a normal
desktop app — including making it appear with a custom icon and a friendly
name like "CV Updater" instead of "run.bat".

There are **three ways to run it**, listed from simplest to most polished.

---

## Option 1 · Quick double-click (`CV Updater.bat`)

The fastest route. No build, no install beyond Python + dependencies.

1. Make sure Python 3.10 is installed (https://www.python.org/downloads/).
2. Once, install dependencies:
   ```cmd
   python -m pip install -r requirements.txt
   ```
3. Double-click **`CV Updater.bat`**.
4. A small console window appears, then your default browser opens
   `http://127.0.0.1:5000` automatically.
5. Edit your CV. Click **⬇️ Export…** to generate DOCX/PDF.
6. When done, click **Quit app** in the page footer (or just close the
   console window).

If you'd rather not see the console window pop up:

- Double-click **`CV Updater (silent).vbs`** — same launcher but completely
  silent (no console window).

### Pin it to your Desktop / Start menu / Taskbar

1. Right-click `CV Updater.bat` (or the `.vbs` file) → **Send to → Desktop
   (create shortcut)**.
2. On the Desktop, right-click the new shortcut → **Properties**:
   - **Change Icon…** → browse to any `.ico` file you like (Windows ships
     with several inside `C:\Windows\System32\imageres.dll` and `shell32.dll`).
   - Optionally rename the shortcut to **CV Updater**.
3. Right-click the shortcut → **Pin to Start** or **Pin to taskbar**.

That's it. From now on, one click on the icon launches the app.

---

## Option 2 · Build a real `.exe` with PyInstaller (recommended)

This packages everything (Python + libraries + templates) into a single
`CV Updater.exe` that you can put anywhere on Windows — no Python required
on the target machine.

1. Make sure Python 3.10 is installed and on your PATH.

2. Open the project folder and double-click **`build_exe.bat`**.
   - It creates an isolated `build-venv\` and installs only the four packages
     CV Writer needs (so unrelated heavy libraries on your machine like
     TensorFlow / PyTorch / OpenCV are NOT bundled).
   - Build takes about 1–2 minutes.

3. When the build finishes, the executable is at:

   ```
   dist\CV Updater.exe
   ```

4. Copy `CV Updater.exe` anywhere — your Desktop, `C:\Tools\`, etc.
   On first run it creates a `data/` and `output/` folder right next to
   itself, where your CV data and exported files live.

5. Right-click the exe → **Pin to Start** / **Pin to taskbar** /
   **Send to → Desktop (create shortcut)**.

> **Note:** PDF export needs Microsoft Word installed (because `docx2pdf`
> drives Word in the background). DOCX export has no such dependency.

### Replace the icon

To bake a custom icon into the .exe:
1. Get a 256×256 `.ico` file (use https://convertio.co/png-ico/ if needed).
2. Edit `build_exe.bat` and add `--icon "your_icon.ico"` to the PyInstaller
   command, then rebuild.

For just the shortcut (no rebuild):
- Right-click your Desktop shortcut → **Properties** → **Change Icon…**

---

## Option 3 · Original `run.bat` (developer mode)

`run.bat` is the original developer-style launcher. It just runs `app.py`
without auto-opening the browser:

```cmd
run.bat
```

Then open `http://127.0.0.1:5000` manually.

---

## Where things live

| Location | What's there |
|---|---|
| `data/cv_data.json` | All your CV content (auto-saved on every change). |
| `data/assets/` | Uploaded profile photo + signature image. |
| `output/` | Generated DOCX and PDF files. |
| `CV_Naimur_Rashid.docx` | Style template — never edited by the app, only read for fonts and layout. |

If you build the `.exe` (Option 2), all four of those live next to
`CV Updater.exe`, not inside the source folder.

---

## Troubleshooting

**"Python is not on PATH"**
> Install Python 3.10 from https://www.python.org/downloads/ and check
> "Add Python to PATH" in the installer.

**PDF export fails**
> Make sure Microsoft Word is installed and not currently displaying a
> dialog. Close any open Word document with the same filename before exporting.

**Browser doesn't open automatically**
> Just open `http://127.0.0.1:5000` (or whichever port is shown in the
> console) manually.

**"Address already in use"**
> The launcher tries ports 5000 → 5050 in order. If all are busy, close
> the previous instance first or restart your machine.

**Build hangs forever or runs out of disk**
> If your global Python has heavy ML libraries (TensorFlow, PyTorch, OpenCV
> etc.), `build_exe.bat` already isolates the build via a fresh venv to
> avoid pulling them in. If you still hit issues, delete `build-venv\` and
> re-run `build_exe.bat`.

---

Need anything tweaked? Open `app.py` (backend), `static/app.js` /
`templates/index.html` (UI), or `cv_writer.py` / `cv2_writer.py` (the
DOCX builders).

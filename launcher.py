"""
launcher.py
-----------
Double-click entry point for the CV Writer app.

Starts the Flask server in a background thread, opens the default
browser, and exits when the user clicks 'Quit app' (or closes the
console window). When packaged with PyInstaller this becomes the
target script for the standalone executable.

Author: MD Naimur Rashid
"""
from __future__ import annotations

import os
import socket
import sys
import threading
import time
import webbrowser
from pathlib import Path

# When packaged with PyInstaller, sys._MEIPASS contains the unpacked path.
# The app.py file expects to find templates/, static/ and CV_Naimur_Rashid.docx
# next to it, so we make sure the working directory is correct.
if getattr(sys, "frozen", False):
    BASE = Path(sys._MEIPASS)  # pyinstaller temp dir
    os.chdir(BASE)
else:
    BASE = Path(__file__).parent.resolve()
    os.chdir(BASE)

# Persistent data and output should live next to the executable, not in the
# (temporary) PyInstaller bundle directory.
if getattr(sys, "frozen", False):
    EXTERNAL_BASE = Path(sys.executable).parent
else:
    EXTERNAL_BASE = BASE
os.environ.setdefault("CV_WRITER_DATA_DIR", str(EXTERNAL_BASE / "data"))
os.environ.setdefault("CV_WRITER_OUTPUT_DIR", str(EXTERNAL_BASE / "output"))

from app import app  # noqa: E402  – must come after chdir / env setup


def _pick_port(start: int = 5000, end: int = 5050) -> int:
    for port in range(start, end + 1):
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
            try:
                s.bind(("127.0.0.1", port))
                return port
            except OSError:
                continue
    return start  # fallback


def main() -> None:
    # On Windows, switch stdout to UTF-8 so any non-ASCII output we print
    # below (or that comes from Flask logs) doesn't crash the launcher.
    try:
        sys.stdout.reconfigure(encoding="utf-8")  # py3.7+
        sys.stderr.reconfigure(encoding="utf-8")
    except Exception:
        pass

    port = _pick_port()
    url = f"http://127.0.0.1:{port}/"

    print()
    print("  =========================================================")
    print("    CV Writer  -  by MD Naimur Rashid")
    print("  =========================================================")
    print(f"\n  Open in browser:  {url}")
    print("  Click 'Quit app' in the page footer to stop the server.\n")

    def _open_browser():
        time.sleep(1.0)
        try:
            webbrowser.open(url)
        except Exception:
            pass

    threading.Thread(target=_open_browser, daemon=True).start()
    try:
        app.run(host="127.0.0.1", port=port, debug=False, use_reloader=False)
    except KeyboardInterrupt:
        pass


if __name__ == "__main__":
    main()

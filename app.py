"""
app.py – Flask UI for editing every section of the CV.

CV Writer / CV Updater
Author: MD Naimur Rashid (https://www.linkedin.com/in/md-naimur-rashid)
"""
from __future__ import annotations

import json
import os
import re
import threading
import uuid
from pathlib import Path

from flask import (Flask, jsonify, render_template, request,
                   send_from_directory)
from werkzeug.utils import secure_filename

from cv_writer import build_cv, default_data, docx_to_pdf
from cv2_writer import build_cv2

BASE_DIR = Path(__file__).parent.resolve()
TEMPLATE_DOCX = BASE_DIR / "CV_Naimur_Rashid.docx"
# Data + output directories can be redirected via env (used by the packaged launcher
# so the user's saved data lives next to the .exe rather than in PyInstaller's
# temporary unpack directory).
DATA_DIR = Path(os.environ.get("CV_WRITER_DATA_DIR", BASE_DIR / "data")).resolve()
DATA_FILE = DATA_DIR / "cv_data.json"
OUTPUT_DIR = Path(os.environ.get("CV_WRITER_OUTPUT_DIR", BASE_DIR / "output")).resolve()
ASSETS_DIR = DATA_DIR / "assets"
ALLOWED_IMAGE = {".png", ".jpg", ".jpeg", ".bmp", ".gif", ".webp"}

app = Flask(__name__, static_folder="static", template_folder="templates")
app.config["MAX_CONTENT_LENGTH"] = 10 * 1024 * 1024  # 10 MB
_lock = threading.Lock()


def _safe_filename(name: str) -> str:
    """Sanitize a person's name for use in a filename."""
    name = (name or "User").strip() or "User"
    # Strip diacritics-free, keep ASCII alnum and replace whitespace with _
    safe = re.sub(r"\s+", "_", name)
    safe = re.sub(r"[^A-Za-z0-9_\-]", "", safe)
    return safe or "User"


def _default_filename(data: dict) -> str:
    name = (data.get("header", {}) or {}).get("name", "")
    return f"CVof_{_safe_filename(name)}"


def _migrate_data(data: dict) -> dict:
    """Apply forward-compatible upgrades to old data formats."""
    for sec in data.get("sections", []):
        if sec.get("type") == "reference" and "items" not in sec:
            legacy = {
                "name": sec.pop("name", ""),
                "rest": sec.pop("rest", ""),
                "details": sec.pop("details", ""),
            }
            sec["items"] = [legacy] if any(legacy.values()) else []
    # Drop legacy CV2-only fields if present from earlier versions
    data.pop("cv2", None)
    data.pop("personal", None)
    data.setdefault("images", {"profile": "", "signature": ""})
    return data


def load_data() -> dict:
    if DATA_FILE.exists():
        try:
            data = json.loads(DATA_FILE.read_text(encoding="utf-8"))
            data = _migrate_data(data)
            save_data(data)
            return data
        except json.JSONDecodeError:
            pass
    data = _migrate_data(default_data())
    save_data(data)
    return data


def save_data(data: dict) -> None:
    DATA_FILE.parent.mkdir(parents=True, exist_ok=True)
    DATA_FILE.write_text(json.dumps(data, indent=2, ensure_ascii=False),
                         encoding="utf-8")


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/api/data", methods=["GET"])
def api_get_data():
    return jsonify(load_data())


@app.route("/api/data", methods=["POST"])
def api_save_data():
    payload = request.get_json(force=True) or {}
    payload.setdefault("header", {})
    payload.setdefault("sections", [])
    save_data(payload)
    return jsonify({"ok": True})


@app.route("/api/export", methods=["POST"])
def api_export():
    payload = request.get_json(silent=True) or {}
    folder_in = (payload.get("folder") or "").strip()
    filename_in = (payload.get("filename") or "").strip()
    want_docx = payload.get("docx", True)
    want_pdf = payload.get("pdf", True)
    want_cv1 = payload.get("cv1", True)
    want_cv2 = payload.get("cv2", False)
    if not (want_docx or want_pdf):
        return jsonify({"ok": False, "error": "Choose at least DOCX or PDF."}), 400
    if not (want_cv1 or want_cv2):
        return jsonify({"ok": False, "error": "Choose at least one CV style."}), 400

    data = load_data()

    # Resolve output folder
    folder = Path(folder_in).expanduser() if folder_in else OUTPUT_DIR
    try:
        folder = folder.resolve()
        folder.mkdir(parents=True, exist_ok=True)
    except OSError as exc:
        return jsonify({"ok": False, "error": f"Folder error: {exc}"}), 400

    # Resolve base filename (without extension or style suffix)
    base = filename_in or _default_filename(data)
    base = re.sub(r"\.(docx|pdf)$", "", base, flags=re.IGNORECASE).strip()
    if not base:
        base = _default_filename(data)

    is_default_folder = (folder == OUTPUT_DIR.resolve())
    result = {
        "ok": True,
        "folder": str(folder),
        "filename": base,
        "is_default_folder": is_default_folder,
        "files": [],  # list of {style, kind, path, url?}
    }

    def _produce(style_label: str, builder, suffix: str):
        out_name = f"{base}{suffix}"
        docx_path = folder / f"{out_name}.docx"
        pdf_path = folder / f"{out_name}.pdf"
        try:
            builder(str(docx_path))
        except PermissionError:
            return f"Cannot write '{docx_path.name}'. Close the file in Word and try again."
        if want_docx:
            entry = {"style": style_label, "kind": "docx", "path": str(docx_path)}
            if is_default_folder:
                entry["url"] = f"/output/{docx_path.name}"
            result["files"].append(entry)
        if want_pdf:
            try:
                docx_to_pdf(str(docx_path), str(pdf_path))
                entry = {"style": style_label, "kind": "pdf", "path": str(pdf_path)}
                if is_default_folder:
                    entry["url"] = f"/output/{pdf_path.name}"
                result["files"].append(entry)
            except Exception as exc:
                result.setdefault("pdf_errors", []).append({"style": style_label, "error": str(exc)})
        if not want_docx:
            try:
                docx_path.unlink(missing_ok=True)
            except Exception:
                pass
        return None

    suffix1 = "" if not want_cv2 else "_cv1"
    suffix2 = "" if not want_cv1 else "_cv2"

    with _lock:
        if want_cv1:
            err = _produce(
                "CV1",
                lambda p: build_cv(str(TEMPLATE_DOCX), p, data),
                suffix1,
            )
            if err:
                return jsonify({"ok": False, "error": err}), 400
        if want_cv2:
            err = _produce(
                "CV2",
                lambda p: build_cv2(str(TEMPLATE_DOCX), p, data, ASSETS_DIR),
                suffix2,
            )
            if err:
                return jsonify({"ok": False, "error": err}), 400

    return jsonify(result)


# ---------------------------------------------------------------------------
# Image upload / removal
# ---------------------------------------------------------------------------

@app.route("/api/upload-image", methods=["POST"])
def api_upload_image():
    """Save an uploaded image (profile or signature) and return its filename."""
    kind = request.form.get("kind", "")
    if kind not in ("profile", "signature"):
        return jsonify({"ok": False, "error": "Invalid image kind."}), 400
    if "file" not in request.files:
        return jsonify({"ok": False, "error": "No file uploaded."}), 400
    file = request.files["file"]
    if not file.filename:
        return jsonify({"ok": False, "error": "Empty filename."}), 400

    ext = Path(file.filename).suffix.lower()
    if ext not in ALLOWED_IMAGE:
        return jsonify({"ok": False, "error": f"Unsupported image type: {ext}"}), 400

    ASSETS_DIR.mkdir(parents=True, exist_ok=True)
    safe_kind = secure_filename(kind)
    unique = uuid.uuid4().hex[:10]
    saved_name = f"{safe_kind}_{unique}{ext}"
    file.save(ASSETS_DIR / saved_name)

    # Update JSON (and remove the previous image of this kind if any)
    data = load_data()
    images = data.setdefault("images", {})
    old = images.get(kind)
    images[kind] = saved_name
    save_data(data)
    if old and old != saved_name:
        try:
            (ASSETS_DIR / old).unlink(missing_ok=True)
        except Exception:
            pass

    return jsonify({"ok": True, "filename": saved_name,
                    "url": f"/assets/{saved_name}"})


@app.route("/api/remove-image", methods=["POST"])
def api_remove_image():
    payload = request.get_json(silent=True) or {}
    kind = payload.get("kind", "")
    if kind not in ("profile", "signature"):
        return jsonify({"ok": False, "error": "Invalid kind."}), 400
    data = load_data()
    images = data.setdefault("images", {})
    old = images.get(kind)
    images[kind] = ""
    save_data(data)
    if old:
        try:
            (ASSETS_DIR / old).unlink(missing_ok=True)
        except Exception:
            pass
    return jsonify({"ok": True})


@app.route("/assets/<path:filename>")
def serve_asset(filename):
    return send_from_directory(ASSETS_DIR, filename)


@app.route("/api/defaults", methods=["GET"])
def api_defaults():
    """Return default folder and filename for the export form."""
    data = load_data()
    return jsonify({
        "default_folder": str(OUTPUT_DIR.resolve()),
        "default_filename": _default_filename(data),
    })


@app.route("/output/<path:filename>")
def download(filename):
    return send_from_directory(OUTPUT_DIR, filename, as_attachment=True)


@app.route("/api/reset", methods=["POST"])
def api_reset():
    data = _migrate_data(default_data())
    save_data(data)
    return jsonify({"ok": True, "data": data})


@app.route("/api/quit", methods=["POST"])
def api_quit():
    """Stop the local server gracefully (used by the 'Quit app' button)."""
    def _shutdown():
        import time
        time.sleep(0.4)
        os._exit(0)
    threading.Thread(target=_shutdown, daemon=True).start()
    return jsonify({"ok": True})


if __name__ == "__main__":
    host = os.environ.get("HOST", "127.0.0.1")
    port = int(os.environ.get("PORT", "5000"))
    print(f"\n  CV Writer running at  http://{host}:{port}\n")
    app.run(host=host, port=port, debug=False)

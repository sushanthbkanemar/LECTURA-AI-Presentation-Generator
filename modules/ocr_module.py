import os
import pytesseract
from pdf2image import convert_from_path
from pdf2image.exceptions import PDFInfoNotInstalledError
import pytesseract

pytesseract.pytesseract.tesseract_cmd = r"C:\Program Files\Tesseract-OCR\tesseract.exe"
# allow external configuration of the tesseract binary path so users
# can point to a non‑standard installation.  The environment variable
# ``TESSERACT_CMD`` is respected first; otherwise pytesseract will fall
# back to whatever it finds on the system PATH.  On Windows the default
# installer places the executable in ``C:\Program Files\Tesseract-OCR\``
# which should be added to PATH or specified explicitly.
if "TESSERACT_CMD" in os.environ:
    pytesseract.pytesseract.tesseract_cmd = os.environ["TESSERACT_CMD"]


import subprocess

def extract_text_from_pdf(pdf_path):
    """Extract text from the given PDF file.
    Attempts fast extraction using pdftotext first.
    Falls back to OCR via pdf2image and pytesseract if needed.
    """
    
    # 1. FAST PATH: Attempt direct text extraction using pdftotext
    try:
        poppler_path = os.getenv("POPPLER_PATH")
        pdftotext_cmd = "pdftotext"
        if poppler_path:
            cmd_path = os.path.join(poppler_path, "pdftotext")
            if os.path.exists(cmd_path) or os.path.exists(cmd_path + ".exe"):
                pdftotext_cmd = cmd_path
                
        result = subprocess.run([pdftotext_cmd, pdf_path, "-"], capture_output=True, text=True, encoding="utf-8")
        if result.returncode == 0:
            fast_text = result.stdout.strip()
            # If we got substantial text, skip OCR completely!
            if len(fast_text) > 100:
                print("Extracted text instantly using pdftotext.")
                return fast_text
    except Exception as e:
        print(f"Fast extraction failed, falling back to OCR: {e}")

    # 2. SLOW PATH: OCR fallback
    print("Falling back to OCR text extraction...")
    poppler_path = os.getenv("POPPLER_PATH")
    try:
        if poppler_path:
            images = convert_from_path(pdf_path, poppler_path=poppler_path)
        else:
            images = convert_from_path(pdf_path)
    except PDFInfoNotInstalledError as exc:
        raise RuntimeError(
            "Poppler is required by pdf2image but not found. ``pdfinfo`` "
            "must be installed and on your PATH (or set POPPLER_PATH). "
            "Visit https://poppler.freedesktop.org/ for downloads." ) from exc

    text = ""

    for img in images:
        try:
            text += pytesseract.image_to_string(img)
        except pytesseract.pytesseract.TesseractNotFoundError as exc:
            # re‑raise with a more actionable message
            raise RuntimeError(
                "Tesseract OCR executable not found. Install Tesseract and make sure "
                "it's on your PATH (or set TESSERACT_CMD env var to its full path). "
                "See https://github.com/tesseract-ocr/tesseract for downloads."
            ) from exc

    return text
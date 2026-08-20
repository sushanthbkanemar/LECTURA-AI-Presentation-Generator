# LECTURA Application

This repository is a Flask-based OCR and content generation tool.

## System Dependencies

Certain functionality relies on external command-line utilities:

### 1. Tesseract OCR

- Required by `pytesseract` for optical character recognition.
- Install the [Tesseract binary](https://github.com/tesseract-ocr/tesseract) for your OS.
  - On **Windows** you can use the installer from the [UB Mannheim builds](https://github.com/UB-Mannheim/tesseract/wiki).
  - After installation, add the installation directory (e.g. `C:\Program Files\Tesseract-OCR`) to your `PATH` environment variable.
  - Alternatively, set the `TESSERACT_CMD` environment variable to the full executable path.

### 2. Poppler

- Used by `pdf2image` to render PDF pages as images (`pdfinfo` and `pdftoppm`).
- Download a binary distribution from https://poppler.freedesktop.org/ (Windows)
  and add its `bin` folder to `PATH`, or set `POPPLER_PATH` environment variable.

### 3. Graphviz

- Required by the `graphviz` Python package to render diagrams.
- Install the [Graphviz binary](https://graphviz.org/download/) for your OS.
  - On **Windows**, download the MSI installer and run it.
  - After installation, add the `bin` directory (e.g. `C:\Program Files\Graphviz\bin`) to your `PATH`.
  - Alternatively, set the `GRAPHVIZ_DOT` environment variable to the full path to `dot.exe`.

## Python Setup

Create and activate a virtual environment, then install requirements:

```powershell
python -m venv lectura_env
.\lectura_env\Scripts\activate
pip install -r requirements.txt
```

## Usage

Run the Flask app:

```powershell
set FLASK_APP=app.py
flask run
```

Upload a PDF through the web interface to extract text and generate quizzes.

---

Please refer to the source code comments in `modules/ocr_module.py` for more details.
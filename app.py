from flask import Flask, render_template, request, send_file, jsonify
import os

from modules.ocr_module import extract_text_from_pdf
from modules.preprocess import preprocess_text
from modules.slide_balancer import balance_slides
from modules.image_extractor import extract_images_with_page
from modules.slide_generator import generate_slides
from modules.quiz_generator import generate_questions
from modules.assignment_generator import generate_assignments
from modules.ppt_generator import create_ppt

app = Flask(__name__)

UPLOAD_FOLDER = "uploads"
OUTPUT_FOLDER = "generated_ppts"

os.makedirs(UPLOAD_FOLDER, exist_ok=True)
os.makedirs(OUTPUT_FOLDER, exist_ok=True)


@app.route("/")
def home():
    return render_template("index.html")


@app.route("/generate", methods=["POST"])
def generate():

    if "pdf" not in request.files:
        return jsonify({"error": "No file uploaded"}), 400

    file = request.files["pdf"]

    if file.filename == "":
        return jsonify({"error": "No file selected"}), 400

    # -----------------------------------
    # USER OPTIONS
    # -----------------------------------

    slide_count = int(request.form.get("slides", 10))
    question_count = int(request.form.get("questions", 5))
    assignment_question_count = int(request.form.get("assignment_questions", 3))
    difficulty = request.form.get("difficulty", "medium")
    template = request.form.get("template", "blue")
    generation_mode = request.form.get("generation_mode", "both")


    # -----------------------------------
    # SAVE FILE
    # -----------------------------------

    pdf_path = os.path.join(UPLOAD_FOLDER, file.filename)
    file.save(pdf_path)

    print("PDF uploaded")

    # -----------------------------------
    # OCR / TEXT EXTRACTION
    # -----------------------------------

    text = extract_text_from_pdf(pdf_path)

    if not text or len(text.strip()) == 0:
        return jsonify({"error": "Could not extract text from PDF"}), 400

    print("Text extracted")

    # -----------------------------------
    # PREPROCESS TEXT
    # -----------------------------------

    cleaned_text = preprocess_text(text)

    print("Text preprocessing done")

    # -----------------------------------
    # EXTRACT IMAGES FROM PDF
    # -----------------------------------

    images = extract_images_with_page(pdf_path)

    print("Images extracted")

    # -----------------------------------
    # GENERATE SLIDES
    # -----------------------------------

    slides = balance_slides(cleaned_text, slide_count)

    print("Slides generated")

    if request.form.get("assignments") == "true":
        assignment_slide = {
            "title": "Assignment Questions",
            "content": generate_assignments(cleaned_text, assignment_question_count),
            "vocab": [],
            "image": None,
            "is_continuation": False
        }
        slides.append(assignment_slide)
        print("Assignment slide appended")

    # -----------------------------------
    # ATTACH IMAGES TO SLIDES
    # -----------------------------------

    for slide_index, slide in enumerate(slides):

        slide_image = None

        for img in images:
            if img["page"] == slide_index:
                slide_image = img["path"]
                break

        slide["image"] = slide_image

    # -----------------------------------
    # QUIZ GENERATION
    # -----------------------------------

    quiz = []
    if generation_mode in ["quiz", "both"]:
        quiz = generate_questions(slides, question_count)
        print("Quiz generated")

    # -----------------------------------
    # CREATE PPT
    # -----------------------------------

    ppt_path = ""
    if generation_mode in ["ppt", "both"]:
        ppt_path = create_ppt(slides, quiz if generation_mode == "both" else None, template, images)
        print("PPT created")

    # -----------------------------------
    # RETURN JSON DATA FOR PREVIEW
    # -----------------------------------

    return jsonify({
        "status": "success",
        "slides": slides if generation_mode in ["ppt", "both"] else [],
        "quiz": quiz,
        "ppt_file": os.path.basename(ppt_path) if ppt_path else ""
    })

@app.route("/generate_from_json", methods=["POST"])
def generate_from_json():
    data = request.json
    slides = data.get("slides", [])
    quiz = data.get("quiz", [])
    template = data.get("template", "blue")
    
    if not slides and not quiz:
        return jsonify({"error": "No slides or quiz content received for export"}), 400

    # recreate PPT from the edited preview data
    try:
        print(f"Exporting PPT with {len(slides)} content slides and {len(quiz)} quiz questions")
        ppt_path = create_ppt(slides, quiz, template, [])
    except Exception as e:
        print(f"PPT export error: {e}")
        return jsonify({"error": str(e)}), 500
    
    return jsonify({
        "status": "success",
        "ppt_file": os.path.basename(ppt_path)
    })

@app.route("/download/<filename>")
def download(filename):
    file_path = os.path.join(OUTPUT_FOLDER, filename)
    if os.path.exists(file_path):
        return send_file(file_path, as_attachment=True)
    return "File not found", 404

@app.route("/serve_image/<filename>")
def serve_image(filename):
    file_path = os.path.join(OUTPUT_FOLDER, filename)
    if os.path.exists(file_path):
        return send_file(file_path)
    return "Image not found", 404

if __name__ == "__main__":
    app.run(debug=True)

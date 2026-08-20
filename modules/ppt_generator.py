from pptx import Presentation
from pptx.util import Pt, Inches
from pptx.dml.color import RGBColor
from html.parser import HTMLParser
import time

try:
    from PIL import Image
except ImportError:
    Image = None


# ---------- HTML PARSER FOR RICH TEXT ----------
class RichTextParser(HTMLParser):
    def __init__(self):
        super().__init__()
        self.chunks = []
        self.format_stack = [{"bold": False, "italic": False, "underline": False, "strike": False, "sub": False, "sup": False, "font_name": None, "font_size": None}]

    @property
    def current_format(self):
        return self.format_stack[-1]

    def handle_starttag(self, tag, attrs):
        new_format = self.current_format.copy()
        if tag in ["b", "strong"]:
            new_format["bold"] = True
        elif tag in ["i", "em"]:
            new_format["italic"] = True
        elif tag in ["u"]:
            new_format["underline"] = True
        elif tag in ["strike", "del", "s"]:
            new_format["strike"] = True
        elif tag == "sub":
            new_format["sub"] = True
        elif tag == "sup":
            new_format["sup"] = True
        elif tag == "font":
            attrs_dict = dict(attrs)
            if "face" in attrs_dict:
                new_format["font_name"] = attrs_dict["face"].strip("'\"")
            if "size" in attrs_dict:
                size_map = {"1": 12, "2": 14, "3": 18, "4": 24, "5": 32, "6": 40, "7": 48}
                new_format["font_size"] = size_map.get(attrs_dict["size"], 18)
        
        self.format_stack.append(new_format)
        
        if tag == "br":
            self.chunks.append(("\n", self.current_format.copy()))

    def handle_endtag(self, tag):
        if len(self.format_stack) > 1:
            self.format_stack.pop()
        
        if tag in ["div", "p"]:
            # Add a newline for block elements to avoid squishing words
            self.chunks.append(("\n", self.current_format.copy()))

    def handle_data(self, data):
        self.chunks.append((data, self.current_format.copy()))


# ---------- PREMIUM TEMPLATE CONFIGURATIONS ----------
TEMPLATE_CONFIGS = {
    "sunset": {
        "bg": RGBColor(250, 245, 240),      # Sunset warm soft cream
        "text": RGBColor(55, 65, 81),       # Sunset warm charcoal
        "font_title": "Georgia",
        "font_body": "Georgia",
        "title_colors": [
            RGBColor(194, 65, 12),  # terracotta
            RGBColor(180, 83, 9),   # warm amber
            RGBColor(15, 118, 110), # deep teal
            RGBColor(30, 58, 138)   # warm navy
        ]
    },
    "ocean": {
        "bg": RGBColor(240, 244, 248),      # Ocean ice blue
        "text": RGBColor(30, 41, 59),       # slate
        "font_title": "Trebuchet MS",
        "font_body": "Calibri",
        "title_colors": [
            RGBColor(3, 105, 161),  # deep azure
            RGBColor(15, 118, 110), # teal
            RGBColor(2, 132, 199),  # sky blue
            RGBColor(29, 78, 216)   # indigo
        ]
    },
    "midnight": {
        "bg": RGBColor(15, 23, 42),         # Midnight dark slate
        "text": RGBColor(203, 213, 225),    # off-white
        "font_title": "Trebuchet MS",
        "font_body": "Calibri",
        "title_colors": [
            RGBColor(245, 158, 11), # warm gold
            RGBColor(56, 189, 248), # electric cyan
            RGBColor(168, 85, 247)  # bright lavender
        ]
    },
    "forest": {
        "bg": RGBColor(244, 246, 240),      # Forest pale sage
        "text": RGBColor(44, 53, 57),       # moss charcoal
        "font_title": "Georgia",
        "font_body": "Calibri",
        "title_colors": [
            RGBColor(21, 128, 61),  # forest green
            RGBColor(133, 77, 14),  # warm brown
            RGBColor(4, 120, 87)    # emerald
        ]
    },
    "lavender": {
        "bg": RGBColor(248, 246, 252),      # Royal lavender soft background
        "text": RGBColor(59, 42, 80),       # deep plum
        "font_title": "Century Gothic",
        "font_body": "Calibri",
        "title_colors": [
            RGBColor(124, 58, 237), # violet
            RGBColor(192, 38, 211), # magenta
            RGBColor(67, 56, 202)   # indigo
        ]
    },
    # Backwards compatibility
    "blue": {
        "bg": RGBColor(230, 240, 255),
        "text": RGBColor(0, 0, 0),
        "font_title": "Calibri",
        "font_body": "Calibri",
        "title_colors": [RGBColor(0, 102, 204), RGBColor(204, 0, 102), RGBColor(0, 153, 76), RGBColor(255, 102, 0)]
    },
    "green": {
        "bg": RGBColor(230, 255, 240),
        "text": RGBColor(0, 0, 0),
        "font_title": "Calibri",
        "font_body": "Calibri",
        "title_colors": [RGBColor(0, 153, 76), RGBColor(0, 102, 204)]
    },
    "pink": {
        "bg": RGBColor(255, 230, 240),
        "text": RGBColor(0, 0, 0),
        "font_title": "Calibri",
        "font_body": "Calibri",
        "title_colors": [RGBColor(204, 0, 102), RGBColor(255, 102, 0)]
    },
    "dark": {
        "bg": RGBColor(20, 20, 20),
        "text": RGBColor(255, 255, 255),
        "font_title": "Calibri",
        "font_body": "Calibri",
        "title_colors": [RGBColor(255, 255, 255)]
    }
}


# ---------- FORMATTED TEXT APPLIER ----------
def apply_formatted_text(paragraph, html_text, size=12, template="blue", is_title=False, title_index=0):
    config = TEMPLATE_CONFIGS.get(template, TEMPLATE_CONFIGS["sunset"])
    font_name = config["font_title"] if is_title else config["font_body"]

    parser = RichTextParser()
    try:
        parser.feed(html_text)
    except:
        # Fallback if parsing fails
        parser.chunks = [(html_text, {"bold": False, "italic": False, "underline": False, "strike": False, "sub": False, "sup": False})]

    for text, fmt in parser.chunks:
        if not text:
            continue
            
        run = paragraph.add_run()
        run.text = text
        run.font.name = fmt.get("font_name") or font_name
        run.font.size = Pt(fmt.get("font_size") or size)
        
        # Apply formats
        if fmt.get("bold") or is_title:
            run.font.bold = True
        if fmt.get("italic"):
            run.font.italic = True
        if fmt.get("underline"):
            run.font.underline = True
        if fmt.get("strike"):
            run.font.strike = True
        if fmt.get("sub"):
            run.font.subscript = True
        if fmt.get("sup"):
            run.font.superscript = True
            
        # Apply color based on config and title flag
        if is_title:
            colors = config["title_colors"]
            run.font.color.rgb = colors[title_index % len(colors)]
        else:
            run.font.color.rgb = config["text"]


# ---------- FONT SETTER (Fallback) ----------
def set_font(paragraph, size=12, template="blue"):
    config = TEMPLATE_CONFIGS.get(template, TEMPLATE_CONFIGS["sunset"])
    for run in paragraph.runs:
        run.font.name = config["font_body"]
        run.font.size = Pt(size)
        run.font.color.rgb = config["text"]


# ---------- BACKGROUND TEMPLATE ----------
def apply_template(slide, template):
    config = TEMPLATE_CONFIGS.get(template, TEMPLATE_CONFIGS["sunset"])
    fill = slide.background.fill
    fill.solid()
    fill.fore_color.rgb = config["bg"]


def default_content_layout(has_image=False):
    if has_image:
        return {"left": 45, "top": 140, "width": 490, "height": 320}
    return {"left": 45, "top": 140, "width": 810, "height": 320}


def default_image_layout(image_path):
    max_box = {"left": 545, "top": 135, "width": 310, "height": 330}
    fallback = {"left": 570, "top": 145, "width": 285, "height": 310}
    if not Image:
        return fallback

    try:
        with Image.open(image_path) as img:
            natural_width, natural_height = img.size
    except Exception:
        return fallback

    if not natural_width or not natural_height:
        return fallback

    ratio = natural_width / natural_height
    width = max_box["width"]
    height = width / ratio
    if height > max_box["height"]:
        height = max_box["height"]
        width = height * ratio

    width = max(120, round(width))
    height = max(120, round(height))
    return {
        "left": round(max_box["left"] + (max_box["width"] - width) / 2),
        "top": round(max_box["top"] + (max_box["height"] - height) / 2),
        "width": width,
        "height": height,
    }


# ---------- MAIN PPT FUNCTION ----------
def create_ppt(slides, quiz=None, template="blue", images=[]):
    prs = Presentation()

    def px_to_inch(px):
        return px / 90.0

    for i, slide_data in enumerate(slides):
        # Use Blank layout (usually index 6)
        slide_layout = prs.slide_layouts[6]
        slide = prs.slides.add_slide(slide_layout)

        # Apply background
        apply_template(slide, template)

        layout = slide_data.get("layout", {})
        
        # ---------- TITLE ----------
        title_data = layout.get("title", {"left": 45, "top": 40, "width": 810, "height": 86})
        if not slide_data.get("is_continuation", False):
            left = Inches(px_to_inch(title_data["left"]))
            top = Inches(px_to_inch(title_data["top"]))
            width = Inches(px_to_inch(title_data["width"]))
            height = Inches(px_to_inch(title_data["height"]))
            
            title_shape = slide.shapes.add_textbox(left, top, width, height)
            p_title = title_shape.text_frame.paragraphs[0]
            apply_formatted_text(p_title, slide_data.get("title", ""), size=28, template=template, is_title=True, title_index=i)

        # ---------- CONTENT BOX ----------
        image_path = slide_data.get("image")
        fallback_image_layout = default_image_layout(image_path) if image_path else None
        content_fallback = default_content_layout(bool(image_path))
        if fallback_image_layout:
            content_fallback["width"] = max(365, fallback_image_layout["left"] - 73)

        content_data = layout.get("content", content_fallback)
        left = Inches(px_to_inch(content_data["left"]))
        top = Inches(px_to_inch(content_data["top"]))
        width = Inches(px_to_inch(content_data["width"]))
        height = Inches(px_to_inch(content_data["height"]))
        
        textbox = slide.shapes.add_textbox(left, top, width, height)
        tf = textbox.text_frame
        tf.word_wrap = True
        
        bullet_count = len(slide_data.get("content", []))
        body_size = 14 if bullet_count > 6 else 16
        body_spacing = 6 if bullet_count > 6 else 10

        for bullet in slide_data.get("content", []):
            p = tf.add_paragraph()
            p.level = 0
            p.space_after = Pt(body_spacing)
            text_to_apply = bullet
            if not text_to_apply.strip().startswith(("•", "-", "1.", "*", "<")):
                # Try to clean out common html to check for bullet
                if "•" not in text_to_apply[:15]:
                    text_to_apply = "• " + text_to_apply
            apply_formatted_text(p, text_to_apply, size=body_size, template=template)

        # ---------- NOTES (SUMMARY & VOCAB) ----------
        notes_slide = slide.notes_slide
        tf_notes = notes_slide.notes_text_frame
        bullets = slide_data.get("content", [])
        summary = " ".join(bullets[:2]) if bullets else "No content available."
        notes_text = f"SPEAKER NOTES / SUMMARY:\n{summary}\n\n"
        vocab_list = slide_data.get("vocab", [])
        if vocab_list:
            notes_text += "VOCABULARY:\n"
            for v in vocab_list:
                notes_text += f"- {v}\n"
        tf_notes.text = notes_text

        # ---------- IMAGE ----------
        if image_path:
            img_data = layout.get("image", fallback_image_layout or {"left": 570, "top": 145, "width": 285, "height": 310})
            try:
                slide.shapes.add_picture(
                    image_path,
                    Inches(px_to_inch(img_data["left"])),
                    Inches(px_to_inch(img_data["top"])),
                    width=Inches(px_to_inch(img_data["width"])),
                    height=Inches(px_to_inch(img_data["height"]))
                )
            except Exception as e:
                print(f"Image error: {e}")

    # ---------- QUIZ SLIDE ----------
    if quiz:
        questions_per_slide = 3
        for quiz_index in range(0, len(quiz), questions_per_slide):
            quiz_chunk = quiz[quiz_index:quiz_index + questions_per_slide]
            slide = prs.slides.add_slide(prs.slide_layouts[6])
            apply_template(slide, template)

            title_shape = slide.shapes.add_textbox(Inches(0.5), Inches(0.45), Inches(9), Inches(0.8))
            p_title = title_shape.text_frame.paragraphs[0]
            title = "Quiz" if quiz_index == 0 else "Quiz Continued"
            apply_formatted_text(p_title, title, size=28, template=template, is_title=True, title_index=len(slides) + quiz_index)

            textbox = slide.shapes.add_textbox(Inches(0.5), Inches(1.45), Inches(9), Inches(5.0))
            
            tf = textbox.text_frame
            tf.clear()
            tf.word_wrap = True

            for q in quiz_chunk:
                # Convert the HTML grid to PPT tabs to maintain a 2x2 grid
                import re
                q_ppt = re.sub(r"<div[^>]*>A\)", "\nA)", q)
                q_ppt = re.sub(r"<div[^>]*>B\)", "\t\t\tB)", q_ppt)
                q_ppt = re.sub(r"<div[^>]*>C\)", "\nC)", q_ppt)
                q_ppt = re.sub(r"<div[^>]*>D\)", "\t\t\tD)", q_ppt)
                q_ppt = re.sub(r"<div[^>]*>", "", q_ppt)
                q_ppt = q_ppt.replace("</div>", "")
                
                p = tf.add_paragraph()
                p.level = 0
                p.space_after = Pt(14)
                apply_formatted_text(p, q_ppt, size=14, template=template)

    # Save PPT
    output_path = f"generated_ppts/output_{int(time.time())}.pptx"
    prs.save(output_path)

    return output_path

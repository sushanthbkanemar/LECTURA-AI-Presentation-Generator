from modules.summarizer import extractive_summary
from modules.title_generator import generate_title
from modules.vocab_generator import find_difficult_words

def generate_slides(segments):

    slides = []

    for segment in segments:

        sentences = segment.split(".")

        bullets = extractive_summary(sentences, 6)

        title = generate_title(segment)

        vocab = find_difficult_words(bullets)

        slides.append({
            "title": title,
            "content": bullets,
            "vocab": vocab
        })

    return slides
import spacy
import re

# load spacy model
nlp = spacy.load("en_core_web_sm")


# ---------- CLEAN RAW TEXT ----------
def clean_text(text):

    # remove multiple newlines
    text = re.sub(r"\n+", " ", text)

    # remove unwanted special characters (keep basic punctuation)
    text = re.sub(r"[^\w\s.,-]", "", text)

    # remove numbering like 1. 2. 3.
    text = re.sub(r"\b\d+\.\s*", "", text)

    # remove extra spaces
    text = re.sub(r"\s+", " ", text)

    return text.strip()


# ---------- CHECK MEANINGFUL SENTENCE ----------
def is_meaningful(sentence):

    words = sentence.split()

    # too short
    if len(words) < 4:
        return False

    # too many repeated characters (like eeeeeeee)
    char_counts = [sentence.count(c) for c in set(sentence)]
    if max(char_counts) > len(sentence) * 0.4:
        return False

    # very low character diversity (garbage OCR)
    if len(set(sentence)) < 5:
        return False

    return True


# ---------- FILTER USELESS SENTENCES ----------
def filter_sentences(sentences):

    cleaned = []

    for sent in sentences:

        sent = sent.strip()

        # skip empty
        if not sent:
            continue

        # remove known garbage words
        if sent.lower() in ["amended", "ethno"]:
            continue

        # remove meaningless sentences
        if not is_meaningful(sent):
            continue

        cleaned.append(sent)

    return cleaned


# ---------- MAIN PREPROCESS FUNCTION ----------
def preprocess_text(text):

    # step 1: clean text
    text = clean_text(text)

    # step 2: sentence segmentation using spaCy
    doc = nlp(text)
    sentences = [sent.text.strip() for sent in doc.sents]

    # step 3: filter noise
    sentences = filter_sentences(sentences)

    return sentences
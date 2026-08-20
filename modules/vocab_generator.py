import spacy
from nltk.corpus import wordnet

nlp = spacy.load("en_core_web_sm")

def find_difficult_words(sentences):
    text = " ".join(sentences)
    doc = nlp(text)
    vocab = {}
    
    # Simple list of common, long words to exclude from vocabulary
    common_words = {"important", "something", "different", "information", 
                    "available", "including", "therefore", "although", "computer", 
                    "learning", "business", "students", "education", "development", 
                    "understanding", "following", "experience", "management", "services", 
                    "national", "international", "research", "university", "technology", 
                    "community", "children", "problems", "activities"}

    for token in doc:
        word = token.text.lower()
        if token.pos_ in ["NOUN", "PROPN", "VERB", "ADJ"] and not token.is_stop and word.isalpha():
            # Require 9+ characters to ensure we only capture genuinely complex/uncommon words
            if len(word) >= 9 and word not in common_words:
                if word not in vocab:
                    synsets = wordnet.synsets(word)
                    if synsets:
                        meaning = synsets[0].definition()
                        vocab[word] = f"{token.text} – {meaning}"

    # Return all found difficult words without a strict numerical limit
    return list(vocab.values())
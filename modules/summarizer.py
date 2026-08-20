from sklearn.feature_extraction.text import TfidfVectorizer
import numpy as np
from transformers import pipeline


expander = pipeline("text-generation", model="google/flan-t5-small")

def extractive_summary(sentences, n=6):

    vectorizer = TfidfVectorizer()

    tfidf = vectorizer.fit_transform(sentences)

    scores = tfidf.sum(axis=1).A1  # convert sparse to dense 1D array

    ranked = np.argsort(scores)

    selected = [sentences[i] for i in ranked[-n:]]

    return selected


def expand_sentence(sentence):

    prompt = "expand: " + sentence

    result = expander(prompt, max_length=80)

    return result[0]["generated_text"]
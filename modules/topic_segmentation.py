from nltk.tokenize import TextTilingTokenizer

def segment_topics(text):

    tokenizer = TextTilingTokenizer()

    segments = tokenizer.tokenize(text)

    return segments
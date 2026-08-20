import random
import re
import nltk
from nltk.tokenize import word_tokenize
from nltk.tag import pos_tag

# Ensure required NLTK packages are available
try:
    nltk.data.find('taggers/averaged_perceptron_tagger')
except LookupError:
    nltk.download('averaged_perceptron_tagger', quiet=True)
try:
    nltk.data.find('tokenizers/punkt')
except LookupError:
    nltk.download('punkt', quiet=True)

def generate_questions(slides, question_count):
    try:
        questions = []
        
        # 1. Process slide by slide to keep context extremely tight
        slide_pools = []
        
        for slide in slides:
            slide_sentences = []
            slide_nouns = set()
            
            for text in slide.get("content", []):
                text = text.strip()
                if text and len(text.split()) > 6:
                    # Tokenize and tag
                    tokens = word_tokenize(text)
                    tagged = pos_tag(tokens)
                    
                    # Extract high-quality nouns (longer than 3 chars to avoid trivial words)
                    nouns = [word for word, pos in tagged if pos in ['NN', 'NNS', 'NNP'] and len(word) > 3]
                    
                    # Filter out purely numeric or strange strings
                    nouns = [n for n in nouns if n.isalpha()]
                    
                    if nouns:
                        slide_sentences.append((text, nouns))
                        for n in nouns:
                            slide_nouns.add(n)
                            
            if slide_sentences:
                slide_pools.append({
                    "sentences": slide_sentences,
                    "noun_pool": list(slide_nouns)
                })
                
        if not slide_pools:
            return []
            
        random.shuffle(slide_pools)
        
        # 2. Generate questions ensuring options are from the exact same slide context
        pool_idx = 0
        while len(questions) < question_count:
            pool = slide_pools[pool_idx % len(slide_pools)]
            pool_idx += 1
            
            # Pick a random sentence from this slide
            s, sentence_nouns = random.choice(pool["sentences"])
            
            # Target noun to blank out
            target_noun = random.choice(sentence_nouns)
            
            # Create question
            pattern = r'\b' + re.escape(target_noun) + r'\b'
            q_text = re.sub(pattern, "__________", s, count=1)
            
            # Ensure it actually replaced something
            if "__________" not in q_text:
                continue
                
            correct_ans = target_noun
            
            # Distractors from the SAME slide, ensuring they are contextually related
            options = [correct_ans]
            available_distractors = [n for n in pool["noun_pool"] if n.lower() != correct_ans.lower()]
            random.shuffle(available_distractors)
            
            for dist in available_distractors:
                if len(options) >= 4:
                    break
                if dist not in options:
                    options.append(dist)
                    
            # Fallback if the slide didn't have enough unique nouns
            fallback_idx = 0
            generic_fallbacks = ["Implementation", "Structure", "Algorithm", "Framework", "System", "Analysis", "Concept"]
            random.shuffle(generic_fallbacks)
            
            while len(options) < 4:
                options.append(generic_fallbacks[fallback_idx])
                fallback_idx += 1
                
            random.shuffle(options)
            
            labels = ['A', 'B', 'C', 'D']
            q_formatted = f"<strong>Q: {q_text}</strong>"
            q_formatted += f"<div style='display: grid; grid-template-columns: 1fr 1fr; gap: 5px; margin-top: 8px; margin-bottom: 8px;'>"
            for idx, opt in enumerate(options):
                q_formatted += f"<div>{labels[idx]}) {opt}</div>"
            q_formatted += "</div>"
                
            questions.append(q_formatted)
            
        return questions
        
    except Exception as e:
        print("Error generating quiz without LLM:", e)
        return [f"<strong>Q: The main topic of this presentation is __________.</strong><div style='display: grid; grid-template-columns: 1fr 1fr; gap: 5px; margin-top: 8px; margin-bottom: 8px;'><div>A) Option 1</div><div>B) Option 2</div><div>C) Option 3</div><div>D) Option 4</div></div>"] * question_count
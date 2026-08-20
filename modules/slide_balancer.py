from modules.title_generator import generate_title
from modules.vocab_generator import find_difficult_words


def balance_slides(sentences, slide_count):

    # ---------------------------------------
    # Ensure input is list of sentences
    # ---------------------------------------

    if not isinstance(sentences, list):
        raise ValueError("Input must be a list of sentences")

    slides = []

    max_points = 7
    max_chars = 760

    # ---------------------------------------
    # Create slides from sentence chunks
    # ---------------------------------------

    # Group sentences into loose topics first, then pack each slide until it is
    # close to full. The browser preview/export can still split true overflow.
    
    topics = []
    for i in range(0, len(sentences), 10):
        topics.append(sentences[i:i+10])

    for topic_sentences in topics:
        if len(slides) >= slide_count:
            break
            
        topic_title = None
        try:
            topic_title = generate_title(" ".join(topic_sentences[:2]))
        except:
            topic_title = topic_sentences[0][:50]
            
        # Distribute topic sentences across slides
        current_chunk = []
        current_chars = 0
        is_cont = False
        
        for s in topic_sentences:
            # Move to the next slide only when this chunk is near capacity.
            if len(current_chunk) >= max_points or (current_chars + len(s) > max_chars and current_chunk):
                # Save current chunk as a slide
                slides.append({
                    "title": topic_title,
                    "content": current_chunk,
                    "vocab": find_difficult_words(current_chunk),
                    "image": None,
                    "is_continuation": is_cont
                })
                current_chunk = []
                current_chars = 0
                is_cont = True # Next chunks for this topic are continuations
                
                if len(slides) >= slide_count:
                    break
                    
            current_chunk.append(s)
            current_chars += len(s)
            
        if current_chunk and len(slides) < slide_count:
            slides.append({
                "title": topic_title,
                "content": current_chunk,
                "vocab": find_difficult_words(current_chunk),
                "image": None,
                "is_continuation": is_cont
            })

    return slides

import random
from modules.llm_helper import get_llm_generator

def generate_assignments(sentences, count=3):
    try:
        generator = get_llm_generator()
        text = " ".join(sentences)
        
        # We chunk the text if it's too long
        context = text[:1500]
        
        questions = []
        
        # Templates for Post-Graduation level essay questions
        templates_20 = [
            "Critically analyze the concept of '{concept}' as presented in the context of the material. Discuss its broader implications for modern environments and how it can be optimized or adapted for future applications.",
            "Explain '{concept}' in detail. Evaluate the strategic importance of this concept and discuss how organizations can leverage it to achieve significant technological or operational advancements.",
            "Discuss the theoretical foundations of '{concept}'. Compare and contrast its practical benefits with potential challenges, and propose a comprehensive framework for its implementation."
        ]
        
        templates_10 = [
            "Explain the fundamentals of '{concept}' in detail. Discuss the primary benefits and potential challenges associated with its practical application.",
            "Discuss the significance of '{concept}' in modern contexts. How does this concept contribute to overall optimization and efficiency?",
            "Analyze the role of '{concept}' as described in the text. What are the key takeaways, and how can they be applied in real-world scenarios?"
        ]
        
        for i in range(count):
            marks = random.choice([10, 20])
            
            # Use the LLM simply to extract a core, relevant topic or keyword from the text.
            # Small models are much better at extraction than complex formatting.
            prompt = f"Identify the most important topic, technology, or concept discussed in this text in 1 to 4 words.\nText: {context}\nTopic:"
            
            result = generator(prompt, max_new_tokens=15, do_sample=True, temperature=0.9)
            concept = result[0]['generated_text'].strip()
            
            # Clean up the concept if the LLM hallucinates or returns garbage
            if not concept or len(concept) < 3 or len(concept.split()) > 6 or "?" in concept:
                concept = "the core ideas presented in the text"
                
            # Capitalize the concept for better grammar
            concept = concept.title()
            
            # Select a template based on the marks
            if marks == 20:
                q_text = random.choice(templates_20).format(concept=concept)
            else:
                q_text = random.choice(templates_10).format(concept=concept)
                
            q_text = f"{q_text} ({marks} marks)"
            questions.append(f"Q{i+1}: {q_text}")
            
        return questions
    except Exception as e:
        print("Error generating assignments with LLM:", e)
        return [
            "Q1: Critically analyze the core concepts discussed in this document in detail. Discuss its broader significance and future implications. (20 marks)", 
            "Q2: Discuss the benefits of the ideas presented and their practical impact on modern environments. (10 marks)",
            "Q3: Evaluate the arguments presented in the text and propose a comprehensive framework for optimization. (20 marks)"
        ][:count]

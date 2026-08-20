import sys
import os
sys.path.append(os.getcwd())
from modules.llm_helper import get_llm_generator

generator = get_llm_generator()

sentence = "Transfer learning allows a model trained on one task to be repurposed for a second related task."
prompt = f"Write a quiz question that is answered by this sentence:\nSentence: {sentence}\nQuestion:"

res = generator(prompt, max_new_tokens=50, do_sample=True, temperature=0.7)
print("Sentence:", sentence)
print("Generated Question:", res[0]['generated_text'].strip())

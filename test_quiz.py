import sys
import os

# Append the current directory so modules can be imported
sys.path.append(os.getcwd())

from modules.quiz_generator import generate_questions

dummy_slides = [
    {
        "title": "Test Title",
        "content": [
            "Photosynthesis is a process used by plants and other organisms.",
            "It converts light energy into chemical energy.",
            "Cellular respiration is the process of breaking down food to yield energy."
        ],
        "vocab": []
    }
]

questions = generate_questions(dummy_slides, 2)
print(f"Generated {len(questions)} questions:")
for q in questions:
    print(q)

from transformers import AutoModelForSeq2SeqLM, AutoTokenizer

_model = None
_tokenizer = None

def get_llm_generator():
    global _model, _tokenizer
    if _model is None:
        print("Loading HuggingFace model (google/flan-t5-small)... This may take a minute.")
        _tokenizer = AutoTokenizer.from_pretrained("google/flan-t5-small")
        _model = AutoModelForSeq2SeqLM.from_pretrained("google/flan-t5-small")
        
    def generator(prompt, max_new_tokens=150, do_sample=True, temperature=0.7):
        inputs = _tokenizer(prompt, return_tensors="pt")
        outputs = _model.generate(
            **inputs, 
            max_new_tokens=max_new_tokens, 
            do_sample=do_sample, 
            temperature=temperature
        )
        text = _tokenizer.batch_decode(outputs, skip_special_tokens=True)[0]
        return [{"generated_text": text}]
        
    return generator

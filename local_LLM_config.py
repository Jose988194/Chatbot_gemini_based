import ollama

Qwen_llm = "qwen3:4b-instruct"
options = {
    "num_predict": 250,
    "num_ctx": 2048,
    "temperature": 0.6
}

def generate_ollama(prompt_txt):
    response = ollama.chat(
        model=Qwen_llm,
        messages=prompt_txt,
        think=False,
        options=options
    )
    text = response.message.content.strip()

    return text
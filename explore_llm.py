"""
Week 1 exploration: see a small open-source LLM generate text locally.
This uses distilgpt2 (a tiny, older GPT-2 variant) purely to demonstrate
"next-token prediction" in action -- not the model we'll use for the
real chatbot later.
"""

from transformers import pipeline

# `pipeline` downloads the model + tokenizer (first run only, then caches
# them on disk) and wraps them in a simple call-with-text interface.
generator = pipeline("text-generation", model="distilgpt2")

prompt = "The best way to understand how a language model works is"

# do_sample=True -> picks somewhat randomly among likely next words each step,
#                   instead of always the single most likely one (which gets repetitive).
# max_new_tokens  -> how many words/tokens to generate after the prompt.
output = generator(prompt, max_new_tokens=30, do_sample=True, truncation=True)

print("PROMPT:", prompt)
print("GENERATED:", output[0]["generated_text"])
